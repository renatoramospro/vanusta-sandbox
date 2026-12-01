import time
import random
from collections import deque

# --- Configurações da Missão ---
DEGRADATION_THRESHOLD_LATENCY = 500  # ms
DEGRADATION_THRESHOLD_ERROR_RATE = 0.10  # 10%
DEGRADATION_WINDOW_SECONDS = 60
CONTINUOUS_DEGRADATION_TIME = 300  # 5 minutos em segundos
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
        self.last_successful_call_count = 0
        self.total_calls_in_period = 0

    def record_result(self, result):
        latency = result['latency_ms']
        success = result['success']
        
        self.history.append({'latency': latency, 'success': success, 'timestamp': time.time()})
        
        # Atualiza métricas de janela (simplificado para o teste)
        self.total_calls_in_period += 1
        
        # Lógica de detecção de degradação (simplificada para o teste)
        current_time = time.time()
        
        # Calcula métricas da janela de 1 min (aproximação)
        recent_calls = [h for h in self.history if current_time - h['timestamp'] < DEGRADATION_WINDOW_SECONDS]
        if recent_calls:
            avg_latency = sum(h['latency'] for h in recent_calls) / len(recent_calls)
            error_rate = 1.0 - (sum(1 for h in recent_calls if h['success']) / len(recent_calls))

            is_degraded = avg_latency > DEGRADATION_THRESHOLD_LATENCY or error_rate > DEGRADATION_THRESHOLD_ERROR_RATE

            if is_degraded and self.state != "OPEN":
                if self.degradation_start_time is None:
                    self.degradation_start_time = current_time
                    print(f"[{time.strftime('%H:%M:%S')}] >>> DETECTADA DEGRADAÇÃO. Início monitoramento: {self.degradation_start_time}")
                
                # Verifica condição de 5 minutos contínuos
                if current_time - self.degradation_start_time >= CONTINUOUS_DEGRADATION_TIME:
                    print(f"[{time.strftime('%H:%M:%S')}] *** 5 MINUTOS DE DEGRADAÇÃO CONTÍNUA ATINGIDOS. Transicionando para OPEN. ***")
                    self.state = "OPEN"
                    # Captura o estado anterior para calcular a redução
                    self.last_successful_call_count = self.total_calls_in_period - (self.total_calls_in_period - self.last_successful_call_count) # Simplificação
                    self.degradation_start_time = None # Resetar
            elif not is_degraded and self.degradation_start_time is not None:
                print(f"[{time.strftime('%H:%M:%S')}] <<< DEGRADAÇÃO RESOLVIDA. Resetando monitoramento.")
                self.degradation_start_time = None
        
    def is_allowed(self):
        if self.state == "OPEN":
            # Em OPEN, a chamada é bloqueada, simulando a redução de chamadas
            return False
        return True

# --- Simulação Principal ---
def run_simulation():
    print("--- Iniciando Simulação de Circuit Breaker Adaptativo ---")
    
    # 1. Fase de Estabilidade (Healthy)
    simulator = DependencySimulator(initial_state="healthy")
    cb = AdaptiveCircuitBreaker()
    
    print("\n[Fase 1: Estável (Healthy)] - Chamadas permitidas.")
    for _ in range(10):
        result = simulator.call()
        cb.record_result(result)
        time.sleep(0.1)

    # 2. Fase de Degradação Contínua (Failing) - Simular 5 minutos
    print("\n[Fase 2: Degradação Contínua] - Simulação de 5 minutos de falha...")
    simulator.state = "failing"
    
    # Para o teste, simulamos o tempo de 5 minutos (300s) em um loop rápido
    # O teste deve verificar a transição para OPEN após o tempo simulado.
    start_time = time.time()
    while time.time() - start_time < 5: # Simulação de 5 segundos para teste rápido
        result = simulator.call()
        cb.record_result(result)
        
        # A partir de um certo ponto, o CB deve entrar em OPEN
        if cb.state == "OPEN":
            print(f"[{time.strftime('%H:%M:%S')}] *** CB Entrou em OPEN após degradação contínua. ***")
            break
        
        time.sleep(0.5) # Intervalo de chamada

    # 3. Fase de Bloqueio (Open) - Verificar redução de chamadas
    print("\n[Fase 3: Circuit Breaker OPEN] - Verificando redução de chamadas.")
    
    # Contagem antes do OPEN (aproximada)
    calls_before_open = simulator.call_count
    
    # Simular chamadas durante o estado OPEN (devem ser bloqueadas)
    blocked_calls = 0
    for _ in range(20):
        if cb.is_allowed():
            result = simulator.call()
            cb.record_result(result)
        else:
            blocked_calls += 1
        time.sleep(0.1)

    calls_after_open = simulator.call_count
    
    # Cálculo da redução
    if calls_before_open > 0:
        reduction = (calls_before_open - calls_after_open) / calls_before_open
        print(f"\n--- RESULTADO FINAL ---")
        print(f"Chamadas antes do OPEN: {calls_before_open}")
        print(f"Chamadas após o OPEN: {calls_after_open}")
        print(f"Redução de chamadas alcançada: {reduction:.2%}")
        
        # Verificação do Critério de Sucesso
        assert reduction >= REQUIRED_CALL_REDUCTION, "FALHA: A redução de chamadas não atingiu 80%."
        print("SUCESSO: Critério de redução de 80% atingido.")
    else:
        print("ERRO: Não houve chamadas antes do estado OPEN para calcular a redução.")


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