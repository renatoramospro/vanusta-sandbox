import http.server
import threading
import urllib.request
import urllib.parse
import json
import time
import unittest
import socket

# --- 1. Simulação de Backends ---
class MockBackendHandler(http.server.BaseHTTPRequestHandler):
    backend_name = "DEFAULT"

    def do_GET(self):
        self.respond()

    def do_POST(self):
        self.respond()

    def respond(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        # Ecoa os headers recebidos para validação de X-Forwarded-For e Host
        req_headers = {k: v for k, v in self.headers.items()}
        response_data = {
            "backend": self.backend_name, 
            "path": self.path,
            "received_headers": req_headers
        }
        body = json.dumps(response_data).encode("utf-8")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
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

# --- 2. Implementação do Balanceador L7 Completo ---
class L7LoadBalancerHandler(http.server.BaseHTTPRequestHandler):
    rules = []
    backends = {} # name -> [urls]
    round_robin_counters = {}
    counter_lock = threading.Lock()
    preserve_host = True # Qualificação: por padrão preserva, mas configurável

    def do_GET(self):
        self.handle_request_routing()

    def do_POST(self):
        self.handle_request_routing()

    def match_path_prefix(self, request_path, rule_prefix):
        if rule_prefix == "/":
            return True # Raiz casa com qualquer caminho absoluto válido
        
        req_clean = request_path.rstrip("/")
        rule_clean = rule_prefix.rstrip("/")
        
        if req_clean == rule_clean:
            return True
        if request_path.startswith(rule_prefix):
            # Garante fronteira de segmento (ex: /v2/ vs /v2-beta)
            next_char = request_path[len(rule_prefix)]
            if next_char == '/' or rule_prefix.endswith('/'):
                return True
        return False

    def handle_request_routing(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        # Parser robusto para query params repetidos (parse_qs retorna listas)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        method = self.command

        # Normalização de headers para minúsculas (case-insensitive)
        normalized_headers = {k.lower(): v for k, v in self.headers.items()}

        selected_backend_pool = None

        # Avaliação de regras declarativas (Semântica AND composta)
        for rule in self.rules:
            matched = True
            
            # 1. Método HTTP
            if "method" in rule and rule["method"] != method:
                matched = False
            
            # 2. Path prefix com checagem rigorosa de fronteira
            if matched and "path_prefix" in rule:
                if not self.match_path_prefix(path, rule["path_prefix"]):
                    matched = False
            
            # 3. Headers (AND estrito)
            if matched and "headers" in rule:
                for h_key, h_val in rule["headers"].items():
                    hk_lower = h_key.lower()
                    if hk_lower not in normalized_headers or normalized_headers[hk_lower] != h_val:
                        matched = False
                        break
            
            # 4. Query Params (suporte a listas e múltiplos valores)
            if matched and "query_params" in rule:
                for q_key, q_val in rule["query_params"].items():
                    if q_key not in query_params or q_val not in query_params[q_key]:
                        matched = False
                        break

            if matched:
                selected_backend_pool = rule["backend_pool"]
                break

        # Fallback se nenhuma regra casar
        if not selected_backend_pool:
            selected_backend_pool = "default"

        pool_backends = self.backends.get(selected_backend_pool, self.backends["default"])

        # Seleção Round-Robin thread-safe com Lock explícito
        with self.counter_lock:
            counter = self.round_robin_counters.get(selected_backend_pool, 0)
            backend_url = pool_backends[counter % len(pool_backends)]
            self.round_robin_counters[selected_backend_pool] = counter + 1

        # Proxy reverso: encaminhamento para o backend escolhido
        self.proxy_forward(backend_url, parsed_url)

    def proxy_forward(self, backend_url, parsed_url):
        target_url = backend_url + parsed_url.path
        if parsed_url.query:
            target_url += "?" + parsed_url.query

        req_headers = dict(self.headers)
        
        # Gerenciamento de X-Forwarded-For (Append seguro)
        client_ip = self.client_address[0]
        if "X-Forwarded-For" in req_headers:
            req_headers["X-Forwarded-For"] += f", {client_ip}"
        else:
            req_headers["X-Forwarded-For"] = client_ip

        # Tratamento de Host: preservado se configurado, senão reescrito
        if not self.preserve_host:
            parsed_backend = urllib.parse.urlparse(backend_url)
            req_headers["Host"] = parsed_backend.netloc

        body = None
        if "Content-Length" in self.headers:
            content_length = int(self.headers["Content-Length"])
            body = self.rfile.read(content_length)

        req = urllib.request.Request(target_url, data=body, headers=req_headers, method=self.command)
        
        try:
            with urllib.request.urlopen(req) as resp:
                resp_body = resp.read()
                self.send_response(resp.status)
                for k, v in resp.headers.items():
                    if k.lower() not in ["content-encoding", "transfer-encoding"]:
                        self.send_header(k, v)
                self.end_headers()
                self.wfile.write(resp_body)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            self.wfile.write(e.read())
        except Exception as e:
            self.send_response(502)
            self.end_headers()
            self.wfile.write(b'{"error": "Bad Gateway"}')

    _balancer_server_instance = None

# --- 3. Suíte de Testes Automatizados Abrangentes ---
class TestL7LoadBalancerAdvanced(unittest.TestCase):
    balancer_port = 8899

    @classmethod
    def setUpClass(cls):
        ports = {
            "default_1": 8901,
            "default_2": 8902,
            "eu_billing": 8903,
            "v2_pool": 8904,
            "root_pool": 8905
        }
        cls.servers = start_test_backends(ports)

        # Configuração do Balanceador
        L7LoadBalancerHandler.backends = {
            "default": ["http://127.0.0.1:8901", "http://127.0.0.1:8902"],
            "eu_billing": ["http://127.0.0.1:8903"],
            "v2_pool": ["http://127.0.0.1:8904"],
            "root_pool": ["http://127.0.0.1:8905"]
        }

        # Regras declarativas cobrindo todos os cenários exigidos
        L7LoadBalancerHandler.rules = [
            # 1. Regra composta AND (POST + /billing + header X-Region: eu-west + query currency=EUR)
            {
                "method": "POST",
                "path_prefix": "/billing",
                "headers": {"x-region": "eu-west"},
                "query_params": {"currency": ["EUR"]},
                "backend_pool": "eu_billing"
            },
            # 2. Regra com prefixo com barra final (/v2/)
            {
                "path_prefix": "/v2/",
                "backend_pool": "v2_pool"
            },
            # 3. Regra com prefixo raiz (/)
            {
                "path_prefix": "/",
                "backend_pool": "root_pool"
            }
        ]

        cls.balancer_server = http.server.ThreadingHTTPServer(("127.0.0.1", cls.balancer_port), L7LoadBalancerHandler)
        cls.balancer_thread = threading.Thread(target=cls.balancer_server.serve_forever, daemon=True)
        cls.balancer_thread.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.balancer_server.shutdown()
        for s in cls.servers:
            s.shutdown()

    def test_01_composite_and_rule_success(self):
        # POST /billing/invoices?currency=EUR com X-Region: eu-west -> eu_billing
        url = f"http://127.0.0.1:{self.balancer_port}/billing/invoices?currency=EUR"
        req = urllib.request.Request(url, data=b"data", headers={"X-Region": "eu-west"}, method="POST")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "eu_billing")

    def test_02_composite_and_rule_partial_failure(self):
        # Moeda USD em vez de EUR -> deve cair no fallback (root_pool ou default)
        url = f"http://127.0.0.1:{self.balancer_port}/billing/invoices?currency=USD"
        req = urllib.request.Request(url, data=b"data", headers={"X-Region": "eu-west"}, method="POST")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertNotEqual(data["backend"], "eu_billing")

    def test_03_trailing_slash_prefix_boundaries(self):
        # /v2/ items vs /v2 (sem barra final)
        url_valid = f"http://127.0.0.1:{self.balancer_port}/v2/users"
        with urllib.request.urlopen(url_valid) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "v2_pool")

        url_invalid = f"http://127.0.0.1:{self.balancer_port}/v2"
        with urllib.request.urlopen(url_invalid) as resp:
            data = json.loads(resp.read().decode())
            # /v2 sem barra deve cair na regra raiz ou default, mas NÃO em v2_pool se a regra exigir /v2/
            self.assertNotEqual(data["backend"], "v2_pool")

    def test_04_concurrent_load_and_thread_safety(self):
        # Concorrência real com 50 threads simultâneas
        results = []
        def send_req():
            try:
                url = f"http://127.0.0.1:{self.balancer_port}/"
                with urllib.request.urlopen(url) as resp:
                    data = json.loads(resp.read().decode())
                    results.append(data["backend"])
            except Exception as e:
                results.append(str(e))

        threads = [threading.Thread(target=send_req) for _ in range(50)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(results), 50)
        # Verifica se ambos os backends do pool default receberam tráfego sob concorrência
        backends_hit = set(results)
        self.assertIn("default_1", backends_hit)
        self.assertIn("default_2", backends_hit)

    def test_05_xff_and_host_headers(self):
        # Verifica injeção correta de X-Forwarded-For
        url = f"http://127.0.0.1:{self.balancer_port}/"
        req = urllib.request.Request(url, headers={"X-Forwarded-For": "203.0.113.195"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            received_xff = data["received_headers"].get("x-forwarded-for")
            self.assertIn("203.0.113.195", received_xff)
            self.assertTrue(received_xff.endswith("127.0.0.1") or "127.0.0.1" in received_xff)

if __name__ == "__main__":
    unittest.main()