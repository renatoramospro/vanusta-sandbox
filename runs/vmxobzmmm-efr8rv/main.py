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

    def do_PUT(self):
        self.respond()

    def respond(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        req_headers = {k.lower(): v for k, v in self.headers.items()}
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

# --- 2. Implementação do Balanceador de Carga L7 ---
class L7LoadBalancer:
    def __init__(self, routing_rules, backend_pools):
        self.rules = routing_rules
        self.pools = backend_pools
        self.counters = {pool_name: 0 for pool_name in backend_pools}
        self.lock = threading.Lock()

    def select_backend(self, pool_name):
        backends = self.pools[pool_name]
        with self.lock:
            idx = self.counters[pool_name] % len(backends)
            self.counters[pool_name] += 1
            return backends[idx]

    def route_request(self, method, path, headers, query_params, client_ip):
        parsed_url = urllib.parse.urlparse(path)
        path_only = parsed_url.path
        query_dict = urllib.parse.parse_qs(parsed_url.query)

        # Avaliação estrita das regras (da mais específica para a mais genérica)
        for rule in self.rules:
            # 1. Validação de Método
            if "method" in rule and rule["method"].upper() != method.upper():
                continue

            # 2. Validação de Path (com fronteira estrita de segmento)
            matched_path = True
            if "path_exact" in rule:
                if path_only != rule["path_exact"]:
                    matched_path = False
            elif "path_prefix" in rule:
                prefix = rule["path_prefix"]
                if path_only == prefix:
                    matched_path = True
                elif path_only.startswith(prefix):
                    # Garante fronteira de segmento (ex: /api vs /apixyz ou /v2/ vs /v2)
                    if prefix.endswith("/"):
                        matched_path = True
                    else:
                        matched_path = path_only[len(prefix)] == '/'
                else:
                    matched_path = False

            if not matched_path:
                continue

            # 3. Validação de Headers (AND lógico)
            matched_headers = True
            if "headers" in rule:
                for h_name, h_val in rule["headers"].items():
                    req_val = headers.get(h_name.lower())
                    if req_val != h_val:
                        matched_headers = False
                        break
            if not matched_headers:
                continue

            # 4. Validação de Query Parameters (AND lógico)
            matched_query = True
            if "query_params" in rule:
                for q_name, q_val in rule["query_params"].items():
                    actual_vals = query_dict.get(q_name, [])
                    if q_val not in actual_vals:
                        matched_query = False
                        break
            if not matched_query:
                continue

            # Regra correspondida com sucesso
            pool_name = rule["pool"]
            return self.select_backend(pool_name)

        # Fallback padrão
        return self.select_backend("default_pool")


class L7ProxyHandler(http.server.BaseHTTPRequestHandler):
    balancer = None

    def do_GET(self):
        self.proxy_request("GET")

    def do_POST(self):
        self.proxy_request("POST")

    def do_PUT(self):
        self.proxy_request("PUT")

    def proxy_request(self, method):
        client_ip = self.client_address[0]
        headers = {k.lower(): v for k, v in self.headers.items()}
        
        # Injeção segura de X-Forwarded-For
        xff = headers.get("x-forwarded-for")
        if xff:
            headers["x-forwarded-for"] = f"{xff}, {client_ip}"
        else:
            headers["x-forwarded-for"] = client_ip

        backend_addr = self.balancer.route_request(method, self.path, headers, {}, client_ip)
        
        # Encaminhamento para o backend simulado
        url = f"http://{backend_addr[0]}:{backend_addr[1]}{self.path}"
        req_headers = {k: v for k, v in self.headers.items()}
        req_headers["X-Forwarded-For"] = headers["x-forwarded-for"]

        req = urllib.request.Request(url, method=method, headers=req_headers)
        try:
            with urllib.request.urlopen(req) as resp:
                body = resp.read()
                self.send_response(resp.status)
                for k, v in resp.headers.items():
                    if k.lower() not in ["content-length", "transfer-encoding", "connection"]:
                        self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            self.wfile.write(e.read())

    def log_message(self, format, *args):
        pass


# --- 3. Testes Unitários e de Integração Automáticos ---
class TestL7LoadBalancerAdvanced(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend_ports = {
            "billing_1": 8091,
            "billing_2": 8092,
            "v2_1": 8093,
            "default_1": 8094,
            "default_2": 8095
        }
        cls.backend_servers = start_test_backends(cls.backend_ports)
        time.sleep(0.5)

        # Regras ordenadas da mais específica para a mais genérica
        cls.routing_rules = [
            # Regra Composta AND: POST /billing/invoices com header e query param específico
            {
                "method": "POST",
                "path_prefix": "/billing/invoices",
                "headers": {"x-service-auth": "token-xyz"},
                "query_params": {"currency": "EUR"},
                "pool": "billing_pool"
            },
            # Regra de path exato ou prefixo com barra final estrita
            {
                "path_prefix": "/v2/",
                "pool": "v2_pool"
            },
            # Regra raiz padrão (deve ficar por último para não sombrear rotas específicas)
            {
                "method": "GET",
                "path_exact": "/",
                "pool": "default_pool"
            }
        ]

        cls.backend_pools = {
            "billing_pool": [("127.0.0.1", 8091), ("127.0.0.1", 8092)],
            "v2_pool": [("127.0.0.1", 8093)],
            "default_pool": [("127.0.0.1", 8094), ("127.0.0.1", 8095)]
        }

        cls.balancer = L7LoadBalancer(cls.routing_rules, cls.backend_pools)
        L7ProxyHandler.balancer = cls.balancer

        cls.balancer_port = 8090
        cls.balancer_server = http.server.HTTPServer(("127.0.0.1", cls.balancer_port), L7ProxyHandler)
        cls.balancer_thread = threading.Thread(target=cls.balancer_server.serve_forever, daemon=True)
        cls.balancer_thread.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.balancer_server.shutdown()
        cls.balancer_server.server_close()

    def test_01_composite_and_routing(self):
        url = f"http://127.0.0.1:{self.balancer_port}/billing/invoices?currency=EUR"
        req = urllib.request.Request(url, method="POST", headers={"X-Service-Auth": "token-xyz", "Content-Length": "0"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertIn(data["backend"], ["billing_1", "billing_2"])

    def test_02_segment_boundary_api_vs_apixyz(self):
        # Testa /v2 vs /v2/ (o prefixo /v2/ exige barra ou igualdade exata)
        url = f"http://127.0.0.1:{self.balancer_port}/v2"
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            # /v2 não deve cair no pool /v2_pool, mas sim no default_pool
            self.assertIn(data["backend"], ["default_1", "default_2"])

    def test_03_trailing_slash_prefix_boundaries(self):
        url = f"http://127.0.0.1:{self.balancer_port}/v2/users"
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["backend"], "v2_1")

    def test_04_concurrent_load_and_thread_safety(self):
        results = []
        def send_req():
            try:
                url = f"http://127.0.0.1:{self.balancer_port}/"
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req) as resp:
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
        backends_hit = set(results)
        self.assertIn("default_1", backends_hit)
        self.assertIn("default_2", backends_hit)

    def test_05_xff_and_host_headers(self):
        url = f"http://127.0.0.1:{self.balancer_port}/"
        req = urllib.request.Request(url, method="GET", headers={"X-Forwarded-For": "203.0.113.195"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            received_xff = data["received_headers"].get("x-forwarded-for")
            self.assertIn("203.0.113.195", received_xff)
            self.assertTrue(received_xff.endswith("127.0.0.1") or "127.0.0.1" in received_xff)

if __name__ == "__main__":
    unittest.main()