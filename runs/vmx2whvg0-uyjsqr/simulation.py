import time
import random

# --- Configurações ---
MAX_ATTEMPTS = 5
BASE_DELAY = 0.1  # Tempo base para backoff
FAILURE_RATE = 0.7 # 70% de chance de falha inicial

# --- Serviço Simulado ---
class FailingService:
    def __init__(self):
        self.call_count = 0

    def call(self):
        self.call_count += 1
        if random.random() < FAILURE_RATE and self.call_count < 10:
            # Simula falha de rede/timeout
            raise ConnectionError("Simulated Network Failure")
        print(f"  [Serviço] Sucesso na chamada {self.call_count}.")
        return "Data Retrieved"

# --- Estratégias de Retry ---
def retry_naive(service: FailingService):
    """Equívoco Comum: Retry imediato sem backoff."""
    print("\n--- Teste 1: Retry Naive (Falha esperada) ---")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            service.call()
            print(f"Resultado: Sucesso na tentativa {attempt}.")
            return
        except ConnectionError as e:
            print(f"Tentativa {attempt} falhou: {e}. Tentando imediatamente...")
            time.sleep(0.01) # Quase imediato
    print("Resultado: FALHA CRÍTICA - Todas as tentativas falharam.")

def retry_exponential_backoff(service: FailingService):
    """Correto: Retry com Exponential Backoff + Jitter."""
    print("\n--- Teste 2: Exponential Backoff (Sucesso esperado) ---")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            service.call()
            print(f"Resultado: Sucesso na tentativa {attempt}.")
            return
        except ConnectionError as e:
            if attempt == MAX_ATTEMPTS:
                print(f"Resultado: FALHA CRÍTICA - Todas as tentativas falharam.")
                return
            
            # Cálculo do delay: Base * 2^(attempt-1) + Jitter
            delay = BASE_DELAY * (2 ** (attempt - 1)) + random.uniform(0, 0.05)
            print(f"Tentativa {attempt} falhou: {e}. Esperando {delay:.3f}s (Backoff)...")
            time.sleep(delay)

# --- Execução ---
service_naive = FailingService()
service_backoff = FailingService()

# Executa os testes
retry_naive(service_naive)
retry_exponential_backoff(service_backoff)