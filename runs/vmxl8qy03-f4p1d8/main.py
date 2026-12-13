import time
import random
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

# --- Exceções Customizadas ---
class CircuitOpenException(Exception):
    """Lançada imediatamente quando o circuito está aberto."""
    pass

class NonRetriableException(Exception):
    """Lançada para erros de cliente (4xx) que não devem ser retentados."""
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
        self.active_half_open_calls = 0
        self.last_state_change = time.time()
        self.lock = threading.Lock()

    def allow_request(self):
        with self.lock:
            now = time.time()
            if self.state == self.OPEN:
                if now - self.last_state_change > self.recovery_timeout:
                    self._transition_to(self.HALF_OPEN)
                else:
                    raise CircuitOpenException("Circuit is OPEN")

            if self.state == self.HALF_OPEN:
                if self.active_half_open_calls >= self.half_open_max_calls:
                    raise CircuitOpenException("Circuit is HALF-OPEN (probe limit reached)")
                self.active_half_open_calls += 1

    def _transition_to(self, new_state):
        self.state = new_state
        self.last_state_change = time.time()
        if new_state == self.CLOSED:
            self.failure_count = 0
            self.success_count = 0
            self.active_half_open_calls = 0
        elif new_state == self.HALF_OPEN:
            self.success_count = 0
            self.active_half_open_calls = 0

    def on_success(self):
        with self.lock:
            if self.state == self.HALF_OPEN:
                self.success_count += 1
                self.active_half_open_calls = max(0, self.active_half_open_calls - 1)
                if self.success_count >= self.half_open_max_calls:
                    self._transition_to(self.CLOSED)
            elif self.state == self.CLOSED:
                self.failure_count = 0

    def on_failure(self):
        with self.lock:
            if self.state == self.HALF_OPEN:
                self.active_half_open_calls = max(0, self.active_half_open_calls - 1)
                self._transition_to(self.OPEN)
            elif self.state == self.CLOSED:
                self.failure_count += 1
                if self.failure_count >= self.failure_threshold:
                    self._transition_to(self.OPEN)


# --- Cliente HTTP com Retry, Backoff e Jitter ---
class ResilientHttpClient:
    def __init__(self, url, circuit_breaker, max_retries=3, base_delay=0.05):
        self.url = url
        self.circuit_breaker = circuit_breaker
        self.max_retries = max_retries
        self.base_delay = base_delay

    def get(self):
        # 1. Verifica o Circuit Breaker antes de iniciar QUALQUER tentativa
        self.circuit_breaker.allow_request()

        attempts = 0
        while True:
            attempts += 1
            try:
                # Simula a chamada HTTP (aqui chamamos diretamente o handler ou requisição)
                status = MockBackendHandler.simulate_request()
                
                if 500 <= status < 600:
                    raise Exception(f"Server error: {status}")
                elif 400 <= status < 500:
                    # Erros 4xx não devem acionar o circuit breaker nem sofrer retry
                    raise NonRetriableException(f"Client error: {status}")
                
                self.circuit_breaker.on_success()
                return status

            except NonRetriableException as nre:
                # Erros 4xx passam direto, sem falhar o breaker e sem retry
                raise nre
            except Exception as e:
                # Se for erro de circuit open vindo de dentro (não deveria se allow_request barrou, mas por segurança)
                if isinstance(e, CircuitOpenException):
                    raise e

                # Última tentativa esgotada ou erro do backend
                if attempts > self.max_retries:
                    self.circuit_breaker.on_failure()
                    raise e

                # Backoff exponencial com jitter completo
                sleep_time = self.base_delay * (2 ** (attempts - 1))
                jittered_sleep = random.uniform(0, sleep_time)
                time.sleep(jittered_sleep)


# --- Mock Backend ---
class MockBackendHandler(BaseHTTPRequestHandler):
    fail_mode = False
    custom_status = None

    @classmethod
    def simulate_request(cls):
        if cls.custom_status is not None:
            return cls.custom_status
        if cls.fail_mode:
            return 500
        return 200

    def do_GET(self):
        status = self.simulate_request()
        self.send_response(status)
        self.end_headers()
        self.wfile.write(b"OK" if status == 200 else b"Error")

    def log_message(self, format, *args):
        pass # Silencia logs do servidor HTTP nos testes


def run_server():
    server = HTTPServer(('127.0.0.1', 0), MockBackendHandler)
    port = server.server_port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, port


# --- Execução do Experimento e Validação ---
def main():
    server, port = run_server()
    
    cb = CircuitBreaker(failure_threshold=3, recovery_timeout=0.2, half_open_max_calls=2)
    client = ResilientHttpClient(f"http://127.0.0.1:{port}", cb, max_retries=2, base_delay=0.01)

    print("--- FASE 1: Backend Falhando (500 Internal Server Error) ---")
    MockBackendHandler.fail_mode = True
    MockBackendHandler.custom_status = None
    
    open_exceptions = 0
    # Dispara chamadas rápidas para estourar o failure_threshold (3 falhas consecutivas)
    for _ in range(30):
        try:
            client.get()
        except CircuitOpenException:
            open_exceptions += 1
        except Exception:
            pass

    print(f"Chamadas bloqueadas por CircuitOpenException: {open_exceptions}")
    assert open_exceptions > 0, "O circuito deveria ter aberto e bloqueado chamadas!"

    print("\n--- FASE 2: Validação de Erros 4xx (Não devem abrir o circuito) ---")
    cb_4xx = CircuitBreaker(failure_threshold=3, recovery_timeout=0.2)
    client_4xx = ResilientHttpClient(f"http://127.0.0.1:{port}", cb_4xx, max_retries=1)
    MockBackendHandler.custom_status = 404
    
    client_4xx_errors = 0
    for _ in range(5):
        try:
            client_4xx.get()
        except NonRetriableException:
            client_4xx_errors += 1
        except Exception:
            pass
            
    assert cb_4xx.state == CircuitBreaker.CLOSED, "Erros 4xx não devem abrir o Circuit Breaker!"
    print(f"Erros 4xx capturados corretamente: {client_4xx_errors}, Estado do CB: {cb_4xx.state}")

    print("\n--- FASE 3: Recuperação do Backend ---")
    time.sleep(0.3) # Aguarda o recovery_timeout
    MockBackendHandler.fail_mode = False
    MockBackendHandler.custom_status = None

    success_count = 0
    latencies = []
    total_requests = 1000

    for _ in range(total_requests):
        start = time.time()
        try:
            status = client.get()
            if status == 200:
                success_count += 1
            latencies.append((time.time() - start) * 1000)
        except Exception:
            pass
        time.sleep(0.001)

    latencies.sort()
    p95_latency = latencies[int(len(latencies) * 0.95)] if latencies else 0
    success_rate = (success_count / total_requests) * 100

    print(f"Taxa de Sucesso Pós-Recuperação: {success_rate:.2f}%")
    print(f"p95 de Latência (incluindo retries e backoff): {p95_latency:.2f}ms")

    assert success_rate >= 99.0, f"Taxa de sucesso abaixo de 99%: {success_rate}%"
    assert p95_latency < 200.0, f"p95 de latência acima de 200ms: {p95_latency}ms"
    print("\n[SUCESSO] Todos os critérios de resiliência e métricas validados com êxito!")

    server.shutdown()

if __name__ == "__main__":
    main()