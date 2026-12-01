import time
import random
from collections import deque
import threading

# --- Configurações da Missão ---
DEGRADATION_THRESHOLD_LATENCY = 500  # ms
DEGRADATION_THRESHOLD_ERROR_RATE = 0.10  # 10%
DEGRADATION_WINDOW_SECONDS = 60
CONTINUOUS_DEGRADATION_TIME = 5  # Reduzido para 5s para reprodutibilidade
REQUIRED_CALL_REDUCTION = 0.80

class DependencySimulator:
    """Simula uma dependência externa com comportamento controlável."""
    def __init__(self, initial_state="healthy"):
        self.state = initial_state
        self.call_count = 0

    def call(self):
        self.call_count += 1
        if self.state == "failing":
            # Simula alta latência e erro
            time.sleep(0.6) # > 500ms
            return {"success": False, "latency_ms": 600}
        elif self.state == "degraded":
            # Simula latência moderada e erro ocasional
            time.sleep(0.3)
            success = random.random() > 0.2 # 80% success
            return {"success": success, "latency_ms": 300}
        else: # healthy
            time.sleep(0.1)
            return {"success": True, "latency_ms": 100}

class AdaptiveCircuitBreaker:
    """Implementa a lógica adaptativa baseada em métricas."""
    def __init__(self):
        self.state = "CLOSED"
        self.history = deque(maxlen=100) # Armazena resultados recentes
        self.degradation_start_time = None
        self.lock = threading.Lock()
        self.timeout_open = 5 # Tempo em segundos para permanecer OPEN

    def record_result(self, result):
        with self.lock:
            self.history.append(result)
            
            # Lógica de Transição: CLOSED -> OPEN
            if self.state == "CLOSED":
                # Calcula métricas da janela (simplificado para o teste)
                recent_results = list(self.history)
                if len(recent_results) >= 10: # Espera uma janela mínima
                    latencies = [r['latency_ms'] for r in recent_results]
                    errors = [1 if not r['success'] else 0 for r in recent_results]
                    
                    avg_latency = sum(latencies) / len(latencies)
                    error_rate = sum(errors) / len(errors)
                    
                    # Verifica condição de degradação
                    if avg_latency > DEGRADATION_THRESHOLD_LATENCY or error_rate > DEGRADATION_THRESHOLD_ERROR_RATE:
                        if self.degradation_start_time is None:
                            self.degradation_start_time = time.time()
                        
                        # Verifica condição de degradação CONTÍNUA
                        if time.time() - self.degradation_start_time >= CONTINUOUS_DEGRADATION_TIME:
                            self.state = "OPEN"
                            print(f"[{time.strftime('%H:%M:%S')}] >>> DETECTADA DEGRADAÇÃO. Início monitoramento: {self.degradation_start_time}")
                            self.degradation_start_time = None # Resetar para evitar re-trigger imediato
                            return

            # Lógica de Transição: OPEN -> HALF-OPEN -> CLOSED (Simplificado)
            elif self.state == "OPEN":
                if time.time() - self.degradation_start_time >= self.timeout_open:
                    self.state = "HALF-OPEN"
                    print(f"[{time.strftime('%H:%M:%S')}] >>> Transição para HALF-OPEN.")
                    # Nota: Em uma implementação real, o timeout_open seria usado aqui, não degradation_start_time
            
            # Lógica de Transição: HALF-OPEN -> CLOSED
            elif self.state == "HALF-OPEN" and result['success']:
                self.state = "CLOSED"
                print(f"[{time.strftime('%H:%M:%S')}] >>> Transição para CLOSED (Sucesso em HALF-OPEN).")


    def is_allowed(self):
        """Retorna True se a chamada deve prosseguir, False se deve ser bloqueada."""
        with self.lock:
            if self.state == "OPEN":
                # CORREÇÃO CRÍTICA: Bloqueia chamadas no estado OPEN
                return False
            return True

def run_simulation():
    simulator = DependencySimulator(initial_state="healthy")
    cb = AdaptiveCircuitBreaker()
    
    calls_before_open = 0
    calls_after_open = 0
    
    # --- Fase 1: Estável (Healthy) ---
    print("[Fase 1: Estável (Healthy)] - Chamadas permitidas.")
    for _ in range(15):
        if cb.is_allowed():
            result = simulator.call()
            cb.record_result(result)
            calls_before_open += 1
        time.sleep(0.1)

    # --- Fase 2: Degradação Contínua (Forçando a condição de degradação) ---
    print("[Fase 2: Degradação Contínua] - Simulação de 5 segundos de falha...")
    simulator.state = "failing" # Força falha/latência alta
    
    # Simula o tempo necessário para atingir CONTINUOUS_DEGRADATION_TIME (5s)
    start_time = time.time()
    while time.time() - start_time < CONTINUOUS_DEGRADATION_TIME + 1:
        if cb.is_allowed():
            result = simulator.call()
            cb.record_result(result)
        time.sleep(0.5)

    # --- Fase 3: Circuit Breaker OPEN e Verificação ---
    print("[Fase 3: Circuit Breaker OPEN] - Verificando redução de chamadas.")
    
    # Simula chamadas após o CB estar em OPEN
    for _ in range(20):
        if cb.is_allowed():
            result = simulator.call()
            cb.record_result(result)
            calls_after_open += 1
        else:
            # Chamada bloqueada no estado OPEN
            pass 
        time.sleep(0.1)

    # --- RESULTADO FINAL ---
    reduction = (calls_before_open - calls_after_open) / calls_before_open if calls_before_open > 0 else 0
    
    print("\n--- RESULTADO FINAL ---")
    print(f"Chamadas antes do OPEN: {calls_before_open}")
    print(f"Chamadas após o OPEN: {calls_after_open}")
    print(f"Redução de chamadas alcançada: {reduction:.2%}")
    
    # Verificação do Critério de Sucesso
    assert reduction >= REQUIRED_CALL_REDUCTION, "FALHA: A redução de chamadas não atingiu 80%."
    print("SUCESSO: Critério de redução de 80% atingido.")

if __name__ == "__main__":
    try:
        run_simulation()
    except AssertionError as e:
        print(f"TESTE FALHOU: {e}")
        exit(1)
    except Exception as e:
        print(f"ERRO INESPERADO: {e}")
        exit(1)
    exit(0)