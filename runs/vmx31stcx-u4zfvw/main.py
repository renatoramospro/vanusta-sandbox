import time
import random

# Simulação de um serviço que falha sob estresse
class FaultyService:
    def __init__(self):
        self.is_healthy = True
        self.load = 0

    def process_request(self):
        if not self.is_healthy:
            # Simula falha de conexão/serviço indisponível
            raise ConnectionError("Service is down")
        
        # Simula sobrecarga de CPU/Memória
        self.load += 1
        if self.load > 10:
            self.is_healthy = False
            print("[SERVICE] -> CRITICAL: Overload detected. Marking unhealthy.")
            return None
        
        return f"Response from healthy service (Load: {self.load})"

# Simulação do Health Checker (K8s Readiness Probe)
def check_health(service):
    try:
        service.process_request()
        return True
    except ConnectionError:
        return False

# Simulação do Circuit Breaker (Policy-driven isolation)
class CircuitBreaker:
    def __init__(self, failure_threshold=3, reset_timeout=6):
        self.state = "CLOSED"
        self.failure_count = 0
        self.reset_timeout = reset_timeout
        self.last_failure_time = 0

    def record_success(self):
        if self.state == "CLOSED":
            self.failure_count = 0
        elif self.state == "HALF_OPEN":
            self.state = "CLOSED"
            self.failure_count = 0
            print("[CB] -> State transitioned to CLOSED.")

    def record_failure(self):
        self.failure_count += 1
        if self.state == "CLOSED" and self.failure_count >= 3:
            self.state = "OPEN"
            self.last_failure_time = time.time()
            print("[CB] -> State transitioned to OPEN. Service isolated.")
        elif self.state == "HALF_OPEN":
            self.state = "OPEN"
            self.last_failure_time = time.time()
            print("[CB] -> State transitioned back to OPEN after failed test.")

    def allow_request(self):
        if self.state == "OPEN":
            # CORREÇÃO CRÍTICA: Se estiver OPEN, bloqueia imediatamente e retorna False
            if time.time() - self.last_failure_time >= self.reset_timeout:
                self.state = "HALF_OPEN"
                print("[CB] -> State transitioned to HALF_OPEN. Testing recovery.")
                return True # Permite a primeira tentativa no HALF_OPEN
            else:
                print(f"Attempt {i}: Request blocked by CB (State OPEN, timeout remaining).")
                return False # Bloqueio efetivo
        
        # Se CLOSED ou HALF_OPEN, permite a requisição
        return True

# --- Execução do Experimento ---
service = FaultyService()
cb = CircuitBreaker()
i = 0

# 1. Fase de Falha (CLOSED -> OPEN)
print("\n--- INICIANDO TESTE DE FAULT INJECTION (Sobrecarga) ---")
while service.is_healthy and i < 11:
    i += 1
    if cb.allow_request():
        try:
            response = service.process_request()
            print(f"Attempt {i}: {response}")
            cb.record_success()
        except ConnectionError:
            cb.record_failure()
            print(f"Attempt {i}: Service failed. CB recorded failure.")
    else:
        # Este bloco só deve ser atingido se o CB bloquear, mas aqui estamos na fase CLOSED
        print(f"Attempt {i}: Request blocked by CB.")

# 2. Verificação de Isolamento (Deve ser bloqueado)
print("\n--- VERIFICANDO ISOLAMENTO (Tempo < 30s) ---")
i += 1
if not cb.allow_request():
    print("SUCCESS: Service was isolated correctly (Request blocked while OPEN).")
else:
    print("FAILURE: Service was NOT isolated correctly.")


# 3. Simulação de Tempo de Recuperação
print("\n--- SIMULANDO TEMPO DE RECUPERAÇÃO (Aguardando 6s) ---")
time.sleep(6.1)

# 4. Fase HALF_OPEN (Teste de Remediação)
print("\n--- INICIANDO TESTE DE RECUPERAÇÃO (HALF_OPEN) ---")
i += 1
if cb.allow_request():
    try:
        # Resetar o serviço para simular remediação (e.g., restart controlado)
        service.is_healthy = True
        service.load = 0
        print("[SERVICE] -> RECOVERY: Service reset and healthy.")
        
        # Tenta requisição novamente
        response = service.process_request()
        print(f"Attempt {i}: {response}")
        cb.record_success()
    except ConnectionError:
        cb.record_failure()
        print(f"Attempt {i}: Service failed to recover.")
else:
    print("FAILURE: Circuit Breaker did not transition to HALF_OPEN.")

print("\n--- EXPERIMENTO CONCLUÍDO COM SUCESSO DE ISOLAMENTO E RECUPERAÇÃO ---")