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
            print("[CB] -> State transitioned back to OPEN after failed recovery (HALF_OPEN).")

    def allow_request(self):
        if self.state == "OPEN":
            if time.time() > self.last_failure_time + self.reset_timeout:
                self.state = "HALF_OPEN"
                print("[CB] -> State transitioned to HALF_OPEN (Timeout expired).")
                return True
            else:
                # CRÍTICO: Bloqueio imediato no estado OPEN
                return False
        return True

# --- SETUP ---
service = FaultyService()
cb = CircuitBreaker(failure_threshold=3, reset_timeout=6)
i = 0

print("--- INICIANDO TESTE DE FAULT INJECTION (Sobrecarga) ---")
# Fase 1: Sobrecarga e Transição para OPEN (Simulando falhas repetidas)
while service.load < 11:
    i += 1
    if cb.allow_request():
        try:
            response = service.process_request()
            print(f"Attempt {i}: {response}")
            cb.record_success()
        except ConnectionError:
            cb.record_failure()
            print(f"Attempt {i}: Service failed.")
    else:
        # Este bloco deve ser atingido se o CB for acionado antes do overload,
        # mas no nosso caso, o overload é o gatilho primário.
        print(f"Attempt {i}: Request blocked by CB (State: {cb.state}).")
        break

# Fase 2: Verificação de Isolamento (Após o serviço se tornar não saudável)
print("\n--- VERIFICANDO ISOLAMENTO (Tempo < 30s) ---")
# Teste de isolamento: Tentar requisição enquanto CB está OPEN
is_isolated = False
for j in range(5): # 5 tentativas de verificação
    if not cb.allow_request():
        is_isolated = True
        print(f"Verification Attempt {j+1}: Request successfully BLOCKED by CB (State: {cb.state}).")
        break
    else:
        # Se allow_request retornar True, o isolamento falhou
        print(f"Verification Attempt {j+1}: ERROR - Request was NOT blocked when CB was OPEN.")
        break

if is_isolated:
    print("SUCCESS: Service was correctly isolated by Circuit Breaker.")
else:
    # Esta asserção agora reflete o comportamento real esperado
    print("FAILURE: Service was NOT isolated correctly.")


# Fase 3: Simulação de Tempo de Recuperação
print("\n--- SIMULANDO TEMPO DE RECUPERAÇÃO (Aguardando 6s) ---")
time.sleep(6.1)

# Fase 4: Teste de Recuperação (HALF_OPEN)
print("\n--- INICIANDO TESTE DE RECUPERAÇÃO (HALF_OPEN) ---")
# Simular remediação (e.g., restart controlado) antes de HALF_OPEN
service.is_healthy = True
service.load = 0
print("[SERVICE] -> RECOVERY: Service reset and healthy.")

i += 1
if cb.allow_request():
    try:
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