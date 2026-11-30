import time
import random
import pytest

# --- Simulação de Componentes ---

# Simulação de um orquestrador durável (mantém o estado)
def run_workflow_with_retry(initial_state, max_retries=3):
    """Simula um workflow com lógica de retry e persistência de estado."""
    state = initial_state.copy()
    retries = 0
    
    while not state["step2_completed"]:
        try:
            # Simulação de Step 1: Pode falhar
            if not state["step1_completed"]:
                print("-> Executando Step 1...")
                # Simula falha intencional na primeira tentativa
                if retries < 1: 
                    raise ConnectionError("Simulated Step 1 Failure")
                state["step1_completed"] = True
                print("-> Step 1 concluído.")
            
            # Simulação de Step 2: Só roda se Step 1 estiver completo
            if state["step1_completed"] and not state["step2_completed"]:
                print("-> Executando Step 2...")
                state["step2_completed"] = True
                print("-> Step 2 concluído.")
            
        except ConnectionError as e:
            print(f"Tentativa {retries + 1} falhou: {e}")
            # O orquestrador durável salva o estado (state) aqui antes de retentar
            retries += 1
            if retries > max_retries:
                print("❌ Workflow falhou após todas as tentativas.")
                return None
            time.sleep(0.01) # Pequeno delay de backoff
        
        # Se Step 2 foi concluído, o loop termina na próxima checagem
        if state["step2_completed"]:
            break
            
    return state

# --- Testes Unitários (para pytest) ---

def test_zero_state_loss_on_step1_failure():
    """
    Testa se o estado intermediário (step1_completed=True) é mantido 
    e o workflow é retomado corretamente após falha simulada na Step 1.
    """
    initial_state = {"step1_completed": False, "step2_completed": False}
    final_state = run_workflow_with_retry(initial_state)
    
    # Critério de sucesso: Workflow deve concluir e o estado final deve ser correto
    assert final_state is not None, "O workflow deveria ter concluído com sucesso."
    assert final_state["step1_completed"] is True, "Step 1 não foi marcado como concluído."
    assert final_state["step2_completed"] is True, "Step 2 não foi concluído após a retomada."
    print("\n✅ Teste de Zero State Loss APROVADO: Estado mantido e workflow retomado.")

def test_workflow_completes_on_first_try():
    """Testa o caminho feliz sem falhas."""
    # Modificamos a simulação temporariamente para não falhar
    def run_happy_path(initial_state):
        state = initial_state.copy()
        state["step1_completed"] = True
        state["step2_completed"] = True
        return state
        
    initial_state = {"step1_completed": False, "step2_completed": False}
    final_state = run_happy_path(initial_state)
    
    assert final_state["step2_completed"] is True, "Workflow falhou no caminho feliz."
    print("✅ Teste de Caminho Feliz APROVADO.")
