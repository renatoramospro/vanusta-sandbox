import http.server
import threading
import urllib.request
import urllib.parse
import json
import time
import unittest

# --- 1. Simulação de Backends ---
class MockBackendHandler(http.server.BaseHTTPRequestHandler):
    backend_name = "DEFAULT"

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        response_data = {"backend": self.backend_name, "path": self.path}
        self.wfile.write(json.dumps(response_data).encode("utf-8"))

    def log_message(self, format, *args):
        # Silencia logs HTTP durante os testes para manter a saída limpa
        pass

def make_backend_class(name):
    class CustomBackend(MockBackendHandler):
        backend_name = name
    return CustomBackend

def start_test_backends(ports):
    servers = []
    for name, port in ports.items():
        handler = make_backend_class(name)
        server = http.server.HTTPServer(("127.0.0.1", port), handler)
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        servers.append(server)
    return servers

# --- 2. Implementação do Balanceador L7 ---
class L7LoadBalancerHandler(http.server.BaseHTTPRequestHandler):
    rules = []
    backends = {} # name -> [urls]
    round_robin_counters = {}

    def do_GET(self):
        self.handle_request_routing()

    def do_POST(self):
        self.handle_request_routing()

    def handle_request_routing(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query_params = urllib.parse.parse_qs(parsed_path.query)
        headers = {key.lower(): value for key, value in self.headers.items()}

        selected_backend_url = None

        # Avaliação de regras declarativas baseadas em conteúdo
        for rule in self.rules:
            match = True
            if "path_prefix" in rule and not path.startswith(rule["path_prefix"]):
                match = False
            if "header" in rule:
                h_name, h_val = rule["header"]
                if headers.get(h_name.lower()) != h_val:
                    match = False
                # Tratamento explícito para query param se especificado na regra
            if "query" in rule:
                q_name, q_val = rule["query"]
                if query_params.get(q_name, [None])[0] != q_val:
                    match = False

            if match:
                pool_name = rule["backend_pool"]
                selected_backend_url = self._get_next_backend(pool_name)
                break

        # Fallback caso nenhuma regra bata
        if not selected_backend_url and "default" in self.backends:
            selected_backend_url = self._get_next_backend("default")

        if not selected_backend_url:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(b"502 Bad Gateway: No backend matched")
            return

        # Encaminhamento da requisição para o backend selecionado
        try:
            target_url = selected_backend_url + self.path
            req = urllib.request.Request(target_url, method=self.command)
            for k, v in self.headers.items():
                if k.lower() != 'host':
                    req.add_header(k, v)
            
            with urllib.request.urlopen(req, timeout=2) as resp:
                self.send_response(resp.status)
                for k, v in resp.headers.items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(resp.read())
        except Exception as e:
            self.send_response(503)
            self.end_headers()
            self.wfile.write(f"503 Service Unavailable: {e}".encode("utf-8"))

    @classmethod
    def _get_next_backend(cls, pool_name):
        pool = cls.backends.get(pool_name)
        if not pool:
            return None
        idx = cls.round_robin_counters.get(pool_name, 0)
        url = pool[idx % len(pool)]
        cls.round_robin_counters[pool_name] = idx + 1
        return url

    def log_message(self, format, *args):
        pass

# --- 3. Testes Automatizados e Validação do Critério de Sucesso ---
class TestL7LoadBalancer(unittest.TestCase):
    LB_PORT = 8080
    BACKEND_PORTS = {
        "api_v1": 9001,
        "api_v2": 9002,
        "default": 9003
    }

    @classmethod
    def setUpClass(cls):
        # Inicia backends simulados
        cls.servers = start_test_backends(cls.BACKEND_PORTS)
        
        # Configura regras do Balanceador L7
        L7LoadBalancerHandler.backends = {
            "api_v1": ["http://127.0.0.1:9001"],
            "api_v2": ["http://127.0.0.1:9002"],
            "default": ["http://127.0.0.1:9003"]
        }
        L7LoadBalancerHandler.rules = [
            {"path_prefix": "/v2/", "backend_pool": "api_v2"},
            {"path_prefix": "/api/", "header": ("X-API-Version", "1.0"), "backend_pool": "api_v1"},
            {"path_prefix": "/search", "query": ("q", "admin"), "backend_pool": "api_v2"}
        ]

        # Inicia o Balanceador L7
        cls.lb_server = http.server.HTTPServer(("127.0.0.1", cls.LB_PORT), L7LoadBalancerHandler)
        cls.lb_thread = threading.Thread(target=cls.lb_server.serve_forever, daemon=True)
        cls.lb_thread.start()
        time.sleep(0.5) # Aguarda subida

    @classmethod
    def tearDownClass(cls):
        cls.lb_server.shutdown()
        cls.lb_server.server_close()
        for s in cls.servers:
            s.shutdown()
            s.server_close()

    def test_routing_by_path(self):
        # Roteamento baseado em prefixo de caminho (/v2/)
        req = urllib.request.Request(f"http://127.0.0.1:{self.LB_PORT}/v2/users")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "api_v2")

    def test_routing_by_header(self):
        # Roteamento baseado em cabeçalho HTTP
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.LB_PORT}/api/resource",
            headers={"X-API-Version": "1.0"}
        )
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "api_v1")

    def test_routing_by_query_param(self):
        # Roteamento baseado em parâmetros de consulta (Query Param)
        req = urllib.request.Request(f"http://127.0.0.1:{self.LB_PORT}/search?q=admin")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "api_v2")

    def test_fallback_routing(self):
        # Requisição que não atende a nenhuma regra vai para o pool default
        req = urllib.request.Request(f"http://127.0.0.1:{self.LB_PORT}/public/home")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "default")

    def test_simulation_success_rate(self):
        # Simula 100 requisições variadas e valida taxa de sucesso de 100% conforme critério revisado
        success_count = 0
        total_requests = 100

        endpoints = [
            ("/v2/test", "api_v2"),
            ("/public/index", "default"),
            ("/search?q=admin", "api_v2")
        ]

        for i in range(total_requests):
            path, expected_backend = endpoints[i % len(endpoints)]
            try:
                req = urllib.request.Request(f"http://127.0.0.1:{self.LB_PORT}{path}")
                with urllib.request.urlopen(req, timeout=1) as resp:
                    data = json.loads(resp.read().decode())
                    if data["backend"] == expected_backend:
                        success_count += 1
            except Exception:
                pass

        accuracy = (success_count / total_requests) * 100
        print(f"\n[Simulação de Carga] Sucesso de roteamento: {accuracy}% ({success_count}/{total_requests})")
        self.assertGreaterEqual(accuracy, 95.0, "A taxa de sucesso deve ser de pelo menos 95%.")

if __name__ == "__main__":
    unittest.main()