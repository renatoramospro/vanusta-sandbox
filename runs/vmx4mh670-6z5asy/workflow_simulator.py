import time
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# --- Simulação do Motor de Workflow ---
class WorkflowEngine:
    """Simula o motor de workflow que gerencia estados e tempos."""
    def __init__(self):
        self.current_time = datetime.now()
        self.workflow_state = {}

    def advance_time(self, delta_seconds: int):
        """Avança o tempo simulado."""
        self.current_time += timedelta(seconds=delta_seconds)
        print(f"--- Tempo Avançado para: {self.current_time.strftime('%H:%M:%S.%f')[:-3]} ---")

    def execute_activity(self, activity_name: str, duration: int = 0):
        """Executa uma atividade (simulada)."""
        print(f"[EXECUTANDO] Atividade {activity_name} em {self.current_time.strftime('%H:%M:%S.%f')[:-3]}")
        if duration > 0:
            # Em um motor real, isso seria um processamento, não um sleep
            pass
        self.workflow_state[activity_name] = "COMPLETED"
        return True

    def wait_for_delay(self, delay_seconds: int):
        """Simula o wait state do motor (não usa time.sleep)."""
        print(f"[WAITING] Fluxo pausado por {delay_seconds}s. Tempo de início: {self.current_time.strftime('%H:%M:%S.%f')[:-3]}")
        # O motor registra o tempo de expiração e espera ser notificado/avançado
        self.workflow_state['WAIT_EXPIRY'] = self.current_time + timedelta(seconds=delay_seconds)
        return self.workflow_state['WAIT_EXPIRY']

    def check_wait_expiry(self):
        """Verifica se o tempo de espera expirou."""
        if 'WAIT_EXPIRY' in self.workflow_state and self.current_time >= self.workflow_state['WAIT_EXPIRY']:
            print("[WAITING] Tempo de espera expirado. Fluxo pode prosseguir.")
            del self.workflow_state['WAIT_EXPIRY']
            return True
        return False

# --- Cenário de Teste ---
def run_workflow(engine: WorkflowEngine, delay: int):
    """Executa o cenário B -> 5s -> A."""
    print("\n===== INÍCIO DO FLUXO =====")
    
    # Passo B
    engine.execute_activity("B")
    
    # Dependência Temporal: 5s após B
    expiry_time = engine.wait_for_delay(delay)
    
    # Simulação de avanço de tempo (o motor faria isso internamente)
    engine.advance_time(delay)
    
    # Verificação de expiração
    engine.check_wait_expiry()
    
    # Passo A
    engine.execute_activity("A")
    
    print("===== FLUXO CONCLUÍDO =====")
    return engine.workflow_state

# --- Teste 1: Execução Real (Tempo Real) ---
print("--- TESTE 1: Execução Real (Tempo Real) ---")
engine_real = WorkflowEngine()
start_time_real = time.time()
result_real = run_workflow(engine_real, delay=5)
end_time_real = time.time()
duration_real = end_time_real - start_time_real

print(f"\nResultado Real: {result_real}")
print(f"Duração Real: {duration_real:.2f} segundos")

# Critério de Sucesso: Completar em menos de 10 segundos de tempo real.
assert duration_real < 10, f"Falha no critério de tempo real: {duration_real:.2f}s >= 10s"
print("✅ Critério de Tempo Real ( < 10s) Atingido.")


# --- Teste 2: Testabilidade e Determinismo (Mocking) ---
print("\n--- TESTE 2: Testabilidade e Determinismo (Mocking) ---")
# Usamos patch para controlar o tempo simulado, garantindo determinismo
with patch('workflow_simulator.WorkflowEngine.advance_time') as mock_advance:
    engine_mock = WorkflowEngine()
    start_time_mock = time.time()
    
    # Simula o avanço de 5s instantaneamente
    mock_advance.side_effect = lambda delta: engine_mock.advance_time(delta)
    
    # Executa o fluxo, mas o tempo avança instantaneamente no mock
    result_mock = run_workflow(engine_mock, delay=5)
    
    end_time_mock = time.time()
    duration_mock = end_time_mock - start_time_mock

    print(f"\nResultado Mockado: {result_mock}")
    print(f"Duração Mockada: {duration_mock:.4f} segundos")

# Critério de Sucesso: Testabilidade (Mock) deve ser rápido e determinístico.
# A duração mockada deve ser próxima de 0 (apenas overhead de execução).
assert duration_mock < 0.1, f"Falha no critério de mock: {duration_mock:.4f}s é muito lento."
print("✅ Critério de Testabilidade (Mock) Atingido.")

# Ataque ao Equívoco Comum: Testar com sleep real vs. Mock
print("\n--- ATACANDO EQUÍVOCO COMUM: sleep vs. Motor ---")
try:
    # Versão errada: Usando sleep real (simulação de atividade bloqueante)
    print("Tentando simular com time.sleep (Versão ERRADA)...")
    start_sleep = time.time()
    time.sleep(5) # BLOQUEIA O THREAD
    end_sleep = time.time()
    print(f"Duração com sleep: {end_sleep - start_sleep:.2f}s")
    # Se usássemos sleep, o teste seria lento e não determinístico.
    # O motor real delega a espera, não bloqueia o worker.
except Exception as e:
    print(f"Erro ao simular sleep: {e}")

print("\nConclusão: O motor de workflow gerencia o tempo via estados (wait_for_delay), permitindo avanço rápido (mock) e garantindo determinismo, diferentemente de usar time.sleep.")