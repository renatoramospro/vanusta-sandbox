import time
import random
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

# --- Exceções Customizadas ---
class CircuitOpenException(Exception):
    """Lançada imediatamente quando o circuito está aberto."""
    pass

# --- Implementação do Circuit Breaker ---
class CircuitBreaker:
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

    def __init__(self, failure_threshold=3, recovery_timeout=0.3, half_open_max_calls=2):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls

        self.state = self.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_state_change = time.time()
        self.lock = threading.Lock()

    def __call__(self, func, *args, **kwargs):
        with self.lock:
            now = time.time()
            if self.state == self.OPEN:
                if now - self.last_state_change > self.recovery_timeout:
                    self._transition_to(self.HALF_OPEN)
                else:
                    raise CircuitOpenException("Circuit is OPEN")

            if self.state == self.HALF_OPEN:
                if self.success_count >= self.half_open_max_calls:
                    raise CircuitOpenException("Circuit is HALF-OPEN (probe limit reached)")

        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result
        except Exception as e:
            if not isinstance(e, CircuitOpenException):
                self.on_failure()
            raise e

    def _transition_to(self, new_state):
        self.state = new_state
        self.last_state_change = time.time()
        if new_state == self.CLOSED:
            self.failure_count = 0
            self.success_count = 0
        elif new_state == self.HALF_OPEN:
            self.success_count = 0

    def on_success(self):
        with self.lock:
            if self.state == self.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.half_open_max_calls:
                    self._transition_to(self.CLOSED)
            elif self.state == self.CLOSED:
                self.failure_count = 0

    def on_failure(self):
        with self.lock:
            if self.state == self.HALF_OPEN:
                self._transition_to(self.OPEN)
            elif self.state == self.CLOSED:
                self.failure_count += 1
                if self.failure_count >= self.failure_threshold:
                    self._transition_to(self.OPEN)


# --- Cliente HTTP com Retry Exponencial, Jitter e Circuit Breaker ---
class ResilientHttpClient:
    def __init__(self, base_url, max_retries=3, backoff_factor=0.05):
        self.base_url = base_url
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.circuit_breaker = CircuitBreaker()

    def _execute_request(self):
        # Simula chamada HTTP via socket/requests local
        import urllib.request
        req = urllib.request.Request(self.base_url)
        try:
            with urllib.request.urlopen(req, timeout=1.0) as response:
                return response.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception:
            raise RuntimeError("Backend unreachable")

    def get(self):
        attempts = 0
        while True:
            attempts += 1
            try:
                # O circuit breaker protege a execução da chamada
                return self.circuit_breaker(self._execute_request)
            except CircuitOpenException:
                # Repassa imediatamente sem tentar retry se o circuito estiver aberto
                raise
            except Exception as e:
                if attempts > self.max_retries:
                    raise e
                
                # Backoff exponencial com jitter completo
                sleep_time = self.backoff_factor * (2 ** (attempts - 1))
                jitter = random.uniform(0, sleep_time * 0.1)
                time.sleep(sleep_time + jitter)


# --- Servidor Mock para Testes ---
class MockBackendHandler(BaseHTTPRequestHandler):
    fail_mode = True

    def do_GET(self):
        if MockBackendHandler.fail_mode:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Internal Server Error")
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

    def log_message(self, format, *args):
        # Silencia logs do servidor HTTP durante os testes
        pass


def run_server(server):
    server.serve_forever()


def main():
    server = HTTPServer(("127.0.0.1", 0), MockBackendHandler)
    server_port = server.server_port
    server_thread = threading.Thread(target=run_server, args=(server,), daemon=True)
    server_thread.start()

    base_url = f"http://127.0.0.1:{server_port}"
    client = ResilientHttpClient(base_url, max_retries=2, backoff_factor=0.01)

    print("--- FASE 1: Backend Falhando (500 Internal Server Error) ---")
    MockBackendHandler.fail_mode = True
    
    open_exceptions = 0
    for _ in range(30):
        try:
            client.get()
        except CircuitOpenException:
            open_exceptions += 1
        except Exception:
            pass
        time.sleep(0.01)

    print(f"Chamadas bloqueadas por CircuitOpenException: {open_exceptions}")
    assert open_exceptions > 0, "O circuito deveria ter aberto e bloqueado chamadas!"

    print("\n--- FASE 2: Recuperação do Backend ---")
    time.sleep(0.4) # Aguarda o recovery_timeout
    MockBackendHandler.fail_mode = False

    success_count = 0
    latencies = []
    total_requests = 100

    for _ in range(total_requests):
        start = time.time()
        try:
            status = client.get()
            if status == 200:
                success_count += 1
            latencies.append((time.time() - start) * 1000)
        except Exception:
            pass
        time.sleep(0.002)

    latencies.sort()
    p95_latency = latencies[int(len(latencies) * 0.95)]
    success_rate = (success_count / total_requests) * 100

    print(f"Taxa de Sucesso Pós-Recuperação: {success_rate}%")
    print(f"p95 de Latência: {p95_latency:.2f}ms")

    assert success_rate >= 99.0, f"Taxa de sucesso abaixo de 99%: {success_rate}%"
    assert p95_latency < 200.0, f"p95 de latência acima de 200ms: {p95_latency}ms"
    print("\n[SUCESSO] Todos os critérios validados com êxito!")

    server.shutdown()

if __name__ == "__main__":
    main()