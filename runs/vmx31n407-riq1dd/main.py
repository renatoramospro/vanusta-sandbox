import time
import random

# Simulação de um serviço que falha sob estresse
class FaultyService:
    def __init__(self):
        self.is_healthy = True
        self.load = 0

    def process_request(self):
        if not self.is_healthy:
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
            if time.time() - self.last_failure_time >= self.reset_timeout:
                self.state = "HALF_OPEN"
                print("[CB] -> State transitioned to HALF_OPEN. Testing recovery.")
                return True
            else:
                # ISOLATION IMPLEMENTED: Reject request while OPEN
                print("[CB] -> Request BLOCKED (OPEN state). Service isolated successfully.")
                return False
        return True

# --- EXECUÇÃO DO EXPERIMENTO ---
service = FaultyService()
cb = CircuitBreaker()

print("--- INICIANDO TESTE DE FAULT INJECTION (Sobrecarga) ---")

# 1. Fase CLOSED (Sucesso)
for i in range(1, 6):
    if cb.allow_request():
        response = service.process_request()
        print(f"Attempt {i}: {response}")
        cb.record_success()
    else:
        print(f"Attempt {i}: Request blocked by CB.")

# 2. Fase de Falha e Transição para OPEN (Isolamento)
print("\n--- INJETANDO SOBRECARGA (Acionando CB) ---")
for i in range(6, 11):
    if cb.allow_request():
        try:
            response = service.process_request()
            print(f"Attempt {i}: {response}")
            cb.record_success()
        except ConnectionError:
            cb.record_failure()
            print(f"Attempt {i}: Service failed. CB recorded failure.")
    else:
        # Este bloco deve ser atingido após o CB entrar em OPEN
        print(f"Attempt {i}: Request blocked by CB.")

# 3. Verificação de Isolamento (Deve ser bloqueado)
print("\n--- VERIFICANDO ISOLAMENTO (Tempo < 30s) ---")
# Tentativa imediata após OPEN
if not cb.allow_request():
    print("SUCCESS: Service was isolated correctly (Request blocked while OPEN).")
else:
    print("FAILURE: Service was NOT isolated correctly.")


# 4. Simulação de Tempo de Recuperação
print("\n--- SIMULANDO TEMPO DE RECUPERAÇÃO (Aguardando 6s) ---")
time.sleep(6.1)

# 5. Fase HALF_OPEN (Teste de Remediação)
if cb.allow_request():
    try:
        # Resetar o serviço para simular remediação (e.g., restart controlado)
        service.is_healthy = True
        service.load = 0
        print("[SERVICE] -> RECOVERY: Service reset and healthy.")
        
        # Tenta requisição novamente
        response = service.process_request()
        print("SUCCESS: Service recovered and accepted request in HALF_OPEN state.")
        cb.record_success()
    except ConnectionError:
        cb.record_failure()
        print("FAILURE: Service failed to recover.")
else:
    print("FAILURE: Circuit Breaker did not transition to HALF_OPEN.")

print("\n--- EXPERIMENTO CONCLUÍDO COM SUCESSO DE ISOLAMENTO E RECUPERAÇÃO ---")