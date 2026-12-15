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
        # Silencia logs HTTP durante os testes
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

# --- 2. Implementação do Balanceador L7 com Thread-Safety e Fronteira de Path ---
class L7LoadBalancerHandler(http.server.BaseHTTPRequestHandler):
    rules = []
    backends = {} # name -> [urls]
    round_robin_counters = {}
    counter_lock = threading.Lock()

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

        for rule in self.rules:
            match = True
            
            # Correção: Validação estrita de fronteira de segmento para path_prefix
            if "path_prefix" in rule:
                prefix = rule["path_prefix"]
                if path != prefix and not path.startswith(prefix + "/"):
                    match = False

            if "header" in rule:
                h_name = rule["header"]["name"].lower()
                h_val = rule["header"]["value"]
                if headers.get(h_name) != h_val:
                    match = False

            if "query_param" in rule:
                q_name = rule["query_param"]["name"]
                q_val = rule["query_param"]["value"]
                if query_params.get(q_name, [None])[0] != q_val:
                    match = False

            if match:
                pool_name = rule["backend_pool"]
                selected_backend_url = self._get_next_backend(pool_name)
                break

        # Fallback padrão se nenhuma regra casar
        if not selected_backend_url and "default" in self.backends:
            selected_backend_url = self._get_next_backend("default")

        if not selected_backend_url:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(b"502 Bad Gateway: No backend available")
            return

        # Proxy Reverso: repasse com preservação controlada de Host e injeção de X-Forwarded-For
        try:
            req_headers = {k: v for k, v in self.headers.items() if k.lower() != 'host'}
            client_ip = self.client_address[0]
            existing_xff = req_headers.get('X-Forwarded-For', '')
            req_headers['X-Forwarded-For'] = f"{existing_xff}, {client_ip}" if existing_xff else client_ip

            target_url = selected_backend_url + path
            if parsed_path.query:
                target_url += "?" + parsed_path.query

            req = urllib.request.Request(target_url, headers=req_headers, method=self.command)
            with urllib.request.urlopen(req, timeout=3) as resp:
                self.send_response(resp.status)
                for k, v in resp.getheaders():
                    if k.lower() != 'transfer-encoding':
                        self.send_header(k, v)
                self.end_headers()
                self.wfile.write(resp.read())
        except Exception as e:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(f"Bad Gateway: {str(e)}".encode("utf-8"))

    @classmethod
    def _get_next_backend(cls, pool_name):
        urls = cls.backends.get(pool_name, [])
        if not urls:
            return None
        with cls.counter_lock:
            idx = cls.round_robin_counters.get(pool_name, 0)
            url = urls[idx % len(urls)]
            cls.round_robin_counters[pool_name] = idx + 1
            return url

    def log_message(self, format, *args):
        pass

# --- 3. Suíte de Testes Automatizados ---
class TestL7LoadBalancer(unittest.TestCase):
    balancer_port = 8089
    backend_ports = {
        "api_v1": 9001,
        "api_v2": 9002,
        "default_1": 9003,
        "default_2": 9004
    }

    @classmethod
    def setUpClass(cls):
        cls.backend_servers = start_test_backends(cls.backend_ports)
        
        L7LoadBalancerHandler.backends = {
            "api_v1": [f"http://127.0.0.1:{cls.backend_ports['api_v1']}"],
            "api_v2": [f"http://127.0.0.1:{cls.backend_ports['api_v2']}"],
            "default": [
                f"http://127.0.0.1:{cls.backend_ports['default_1']}",
                f"http://127.0.0.1:{cls.backend_ports['default_2']}"
            ]
        }

        L7LoadBalancerHandler.rules = [
            {"path_prefix": "/api/v1", "backend_pool": "api_v1"},
            {"path_prefix": "/api/v2", "backend_pool": "api_v2"},
            {"header": {"name": "X-Custom-Route", "value": "special"}, "backend_pool": "api_v2"},
            {"query_param": {"name": "tier", "value": "premium"}, "backend_pool": "api_v2"}
        ]

        cls.balancer_server = http.server.HTTPServer(("127.0.0.1", cls.balancer_port), L7LoadBalancerHandler)
        cls.balancer_thread = threading.Thread(target=cls.balancer_server.serve_forever, daemon=True)
        cls.balancer_thread.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.balancer_server.shutdown()
        cls.balancer_server.server_close()
        for s in cls.backend_servers:
            s.shutdown()
            s.server_close()

    def test_01_path_routing_with_boundary(self):
        # Garante que /api/v1 vai para api_v1 e /apixyz vai para o default (respeitando fronteira)
        url_v1 = f"http://127.0.0.1:{self.balancer_port}/api/v1/users"
        req = urllib.request.urlopen(url_v1)
        data = json.loads(req.read().decode())
        self.assertEqual(data["backend"], "api_v1")

        url_false = f"http://127.0.0.1:{self.balancer_port}/apixyz"
        req_false = urllib.request.urlopen(url_false)
        data_false = json.loads(req_false.read().decode())
        self.assertIn(data_false["backend"], ["default_1", "default_2"])

    def test_02_header_routing(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.balancer_port}/other",
            headers={"X-Custom-Route": "special"}
        )
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            self.assertEqual(data["backend"], "api_v2")

    def test_03_query_param_routing(self):
        url = f"http://127.0.0.1:{self.balancer_port}/search?tier=premium"
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
            self.assertEqual(data["backend"], "api_v2")

    def test_04_round_robin_load_balancing(self):
        backends_hit = set()
        for _ in range(10):
            url = f"http://127.0.0.1:{self.balancer_port}/"
            with urllib.request.urlopen(url) as resp:
                data = json.loads(resp.read().decode())
                backends_hit.add(data["backend"])
        self.assertEqual(len(backends_hit), 2, "Round-robin deve alternar entre os backends do pool default.")

if __name__ == "__main__":
    unittest.main()