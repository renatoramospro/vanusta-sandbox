import time
import unittest

class CircuitBreakerOpenException(Exception):
    """Exceção lançada quando o circuito está aberto e bloqueia a requisição."""
    pass

class TimeoutException(Exception):
    """Simulação de timeout de conexão/resposta."""
    pass

class CircuitBreaker:
    def __init__(self, failure_threshold=0.5, recovery_timeout=0.5, half_open_max_calls=2):
        self.failure_threshold = failure_threshold  # 50% de falhas
        self.recovery_timeout = recovery_timeout    # Tempo em segundos para tentar Half-Open
        self.half_open_max_calls = half_open_max_calls
        
        self.state = "CLOSED"
        self.failures = 0
        self.successes = 0
        self.total_calls = 0
        self.last_state_change = time.time()
        self.half_open_calls = 0

    def _reset_counts(self):
        self.failures = 0
        self.successes = 0
        self.total_calls = 0
        self.half_open_calls = 0

    def call(self, func, *args, **kwargs):
        now = time.time()

        # Verifica transição de OPEN para HALF-OPEN
        if self.state == "OPEN":
            if now - self.last_state_change > self.recovery_timeout:
                self.state = "HALF-OPEN"
                self._reset_counts()
                print(f"[TRANSITION] OPEN -> HALF-OPEN (após {self.recovery_timeout}s)")
            else:
                raise CircuitBreakerOpenException("Circuito está ABERTO. Requisição rejeitada rapidamente.")

        try:
            result = func(*args, **kwargs)
            self._handle_success()
            return result
        except TimeoutException as e:
            self._handle_failure()
            raise e
        except Exception as e:
            # Outras exceções também contam como falha estrutural neste modelo
            self._handle_failure()
            raise e

    def _handle_success(self):
        if self.state == "HALF-OPEN":
            self.successes += 1
            self.half_open_calls += 1
            print(f"[HALF-OPEN] Sucesso registrado ({self.successes}/{self.half_open_max_calls})")
            if self.successes >= self.half_open_max_calls:
                self.state = "CLOSED"
                self.last_state_change = time.time()
                self._reset_counts()
                print("[TRANSITION] HALF-OPEN -> CLOSED (sistema recuperado)")
        elif self.state == "CLOSED":
            self.total_calls += 1
            # Mantém estatísticas rolantes simples se necessário

    def _handle_failure(self):
        if self.state == "HALF-OPEN":
            self.state = "OPEN"
            self.last_state_change = time.time()
            print("[TRANSITION] HALF-OPEN -> OPEN (falha detectada no modo de teste)")
        elif self.state == "CLOSED":
            self.failures += 1
            self.total_calls += 1
            failure_rate = self.failures / self.total_calls if self.total_calls > 0 else 0
            print(f"[CLOSED] Falha por timeout registrada. Taxa atual: {failure_rate:.2f} ({self.failures}/{self.total_calls})")
            
            if self.total_calls >= 2 and failure_rate >= self.failure_threshold:
                self.state = "OPEN"
                self.last_state_change = time.time()
                print(f"[TRANSITION] CLOSED -> OPEN (limiar de {self.failure_threshold*100}% atingido)")

class TestCircuitBreaker(unittest.TestCase):
    
    def test_complete_state_machine_lifecycle(self):
        cb = CircuitBreaker(failure_threshold=0.5, recovery_timeout=0.3, half_open_max_calls=2)
        
        # 1. Estado inicial deve ser CLOSED
        self.assertEqual(cb.state, "CLOSED")
        
        def success_func():
            return "OK"

        def timeout_func():
            raise TimeoutException("Timeout simulado no HttpClient")

        # 2. Execuções bem-sucedidas mantêm o circuito CLOSED
        self.assertEqual(cb.call(success_func), "OK")
        self.assertEqual(cb.state, "CLOSED")

        # 3. Induzindo falhas para atingir o limiar de 50% (1 sucesso, 2 timeouts)
        with self.assertRaises(TimeoutException):
            cb.call(timeout_func)
        
        with self.assertRaises(TimeoutException):
            cb.call(timeout_func)

        # O circuito deve ter transicionado para OPEN
        self.assertEqual(cb.state, "OPEN")
        print(f"[CHECK] Estado atual verificado com sucesso: {cb.state}")

        # 4. Requisições em OPEN devem falhar imediatamente sem chamar a função
        with self.assertRaises(CircuitBreakerOpenException):
            cb.call(success_func)

        # 5. Esperando o recovery timeout para entrar em HALF-OPEN
        print("[WAIT] Aguardando o recovery timeout...")
        time.sleep(0.35)

        # A primeira chamada no período de recuperação aciona o HALF-OPEN
        # Vamos fornecer sucessos para fechar o circuito novamente
        res = cb.call(success_func)
        self.assertEqual(cb.state, "HALF-OPEN")
        
        # Segundo sucesso deve fechar o circuito (half_open_max_calls=2)
        res = cb.call(success_func)
        self.assertEqual(cb.state, "CLOSED")
        print(f"[CHECK] Circuito restabelecido com sucesso para o estado: {cb.state}")

if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False)