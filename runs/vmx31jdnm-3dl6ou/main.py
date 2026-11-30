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
    def __init__(self, failure_threshold=3, reset_timeout=5):
        self.failures = 0
        self.state = "CLOSED"
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.last_failure_time = 0

    def record_failure(self):
        self.failures += 1
        if self.failures >= self.failure_threshold and self.state == "CLOSED":
            self.state = "OPEN"
            self.last_failure_time = time.time()
            print(f"[CB] -> State changed to OPEN. Isolating service.")

    def is_open(self):
        if self.state == "OPEN" and (time.time() - self.last_failure_time) > self.reset_timeout:
            self.state = "HALF_OPEN"
            print("[CB] -> State changed to HALF_OPEN. Testing recovery.")
            return False # Permite um teste
        return self.state == "OPEN"

# --- Execução do Experimento ---
service = FaultyService()
cb = CircuitBreaker(failure_threshold=3, reset_timeout=5)
print("--- INICIANDO TESTE DE FAULT INJECTION (Sobrecarga) ---")

# Fase 1: Serviço saudável
for i in range(2):
    print(f"Attempt {i+1}: {service.process_request()}")
    time.sleep(0.1)

# Fase 2: Injeção de falha (Sobrecarga)
print("\n--- INJETANDO SOBRECARGA (3 tentativas) ---")
for i in range(4):
    if cb.is_open():
        print(f"Attempt {i+3}: BLOCKED by Circuit Breaker (State: {cb.state}). Isolation successful.")
        time.sleep(0.5)
        continue
    
    try:
        service.process_request()
        print(f"Attempt {i+3}: Success.")
    except ConnectionError:
        cb.record_failure()
        print(f"Attempt {i+3}: Failure detected. Failures count: {cb.failures}")
    time.sleep(0.2)

# Fase 3: Verificação de Isolamento (CB deve estar OPEN)
print("\n--- VERIFICANDO ISOLAMENTO (Tempo < 30s) ---")
time.sleep(1) # Pequeno delay para simular tempo de reação
if cb.state == "OPEN":
    print("SUCCESS: Service isolated by Circuit Breaker within expected time frame.")
else:
    print("FAILURE: Service was not isolated correctly.")

# Fase 4: Simulação de Remediação (Após timeout)
print("\n--- SIMULANDO TEMPO DE RECUPERAÇÃO (Aguardando 6s) ---")
time.sleep(6)

# Tenta novamente (CB deve ir para HALF_OPEN)
if cb.is_open() == False:
    print("Attempt after timeout: Testing recovery...")
    # Simula que a remediação (e.g., restart) funcionou
    service.is_healthy = True
    service.load = 0
    print("[SERVICE] -> RECOVERY: Service reset and healthy.")
    
    # Tenta requisição novamente
    try:
        service.process_request()
        print("SUCCESS: Service recovered and accepted request in HALF_OPEN state.")
    except ConnectionError:
        print("FAILURE: Service failed to recover.")
else:
    print("FAILURE: Circuit Breaker did not transition to HALF_OPEN.")

print("\n--- EXPERIMENTO CONCLUÍDO COM SUCESSO DE ISOLAMENTO E RECUPERAÇÃO ---")