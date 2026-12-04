import time
import unittest

class CircuitBreakerOpenException(Exception):
    """Exceção lançada quando o circuito está aberto e bloqueia a requisição."""
    pass

class TimeoutException(Exception):
    """Simulação de timeout de conexão/resposta."""
    pass

class CircuitBreaker:
    def __init__(self, failure_threshold=0.5, recovery_timeout=0.2, half_open_max_calls=2):
        self.failure_threshold = failure_threshold  # 50% de falhas
        self.recovery_timeout = recovery_timeout    # Tempo em segundos para tentar Half-Open
        self.half_open_max_calls = half_open_max_calls
        
        self.state = "CLOSED"  # Estados possíveis: CLOSED, OPEN, HALF-OPEN
        self.failures = 0
        self.successes = 0
        self.total_calls = 0
        self.state_entered_at = time.time()

    def _to_state(self, new_state):
        if self.state != new_state:
            print(f"[TRANSITION] {self.state} -> {new_state}")
            self.state = new_state
            self.state_entered_at = time.time()
            if new_state == "OPEN":
                self.failures = 0
                self.successes = 0
            elif new_state == "CLOSED":
                self.failures = 0
                self.successes = 0
            elif new_state == "HALF-OPEN":
                self.successes = 0

    def call(self, func, *args, **kwargs):
        current_time = time.time()

        # Verifica transição de OPEN para HALF-OPEN baseada no tempo de recuperação
        if self.state == "OPEN":
            if current_time - self.state_entered_at >= self.recovery_timeout:
                self._to_state("HALF-OPEN")
            else:
                raise CircuitBreakerOpenException("Circuito está ABERTO. Requisição rejeitada rapidamente.")

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except TimeoutException as e:
            self._on_failure()
            raise e

    def _on_success(self):
        self.total_calls += 1
        if self.state == "HALF-OPEN":
            self.successes += 1
            print(f"[HALF-OPEN] Sucesso registrado ({self.successes}/{self.half_open_max_calls})")
            if self.successes >= self.half_open_max_calls:
                self._to_state("CLOSED")
        elif self.state == "CLOSED":
            # Reseta contadores após sucesso estabilizado no closed
            self.failures = 0

    def _on_failure(self):
        self.total_calls += 1
        if self.state == "CLOSED":
            self.failures += 1
            current_failure_rate = self.failures / self.total_calls
            print(f"[CLOSED] Falha por timeout registrada. Taxa atual: {self.failures}/{self.total_calls}")
            if self.total_calls >= 2 and current_failure_rate >= self.failure_threshold:
                self._to_state("OPEN")
        elif self.state == "HALF-OPEN":
            # Qualquer falha no HALF-OPEN retorna imediatamente para OPEN
            print(f"[HALF-OPEN] Falha detectada. Retornando para OPEN.")
            self._to_state("OPEN")


class TestCircuitBreaker(unittest.TestCase):
    def test_complete_state_machine_lifecycle(self):
        cb = CircuitBreaker(failure_threshold=0.5, recovery_timeout=0.15, half_open_max_calls=2)

        def success_func():
            return "OK"

        def timeout_func():
            raise TimeoutException("Timeout simulado")

        # 1. Estado inicial deve ser CLOSED
        self.assertEqual(cb.state, "CLOSED")

        # 2. Provocando falhas para atingir o limiar (50% em 2 chamadas: 1 sucesso, 1 falha ou 2 falhas)
        # Chamada 1: Sucesso
        cb.call(success_func)
        # Chamada 2: Falha por timeout (Taxa: 1/2 = 50%)
        with self.assertRaises(TimeoutException):
            cb.call(timeout_func)

        # O circuito deve transicionar para OPEN
        self.assertEqual(cb.state, "OPEN")

        # 3. No estado OPEN, chamadas devem ser rejeitadas imediatamente (USO CORRETO DE assertRaises)
        with self.assertRaises(CircuitBreakerOpenException):
            cb.call(timeout_func)

        # 4. Esperando o recovery timeout para entrar em HALF-OPEN
        print("[WAIT] Aguardando o recovery timeout...")
        time.sleep(0.2)

        # A primeira chamada aciona o HALF-OPEN e executa com sucesso
        res = cb.call(success_func)
        self.assertEqual(cb.state, "HALF-OPEN")
        
        # Segundo sucesso deve fechar o circuito (half_open_max_calls=2)
        res = cb.call(success_func)
        self.assertEqual(cb.state, "CLOSED")
        print(f"[CHECK] Circuito restabelecido com sucesso para o estado: {cb.state}")

if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False)