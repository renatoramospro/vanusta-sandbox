import time
import random
import pytest
from threading import Lock, Thread # CORREÇÃO: Importar Thread e Lock

# --- Simulação de Componentes Duráveis e Atômicos ---

# Simulação de um repositório de estado atômico (ex: DynamoDB com Condicional Write)
# Usamos um dicionário global protegido por Lock para simular atomicidade em um ambiente de teste único.
DURABLE_STATE_STORE = {}
STATE_LOCK = Lock()

def atomic_update_state(workflow_id, state_data, expected_version=0):
    """Simula uma escrita condicional atômica. Só escreve se a versão esperada for a atual."""
    with STATE_LOCK:
        current_state = DURABLE_STATE_STORE.get(workflow_id, {"version": 0, "state": {}})
        
        if current_state["version"] != expected_version:
            # Falha de concorrência/versão: outro processo atualizou primeiro
            return False, current_state["version"]
        
        # Sucesso: Atualiza estado e incrementa versão
        new_state = state_data
        DURABLE_STATE_STORE[workflow_id] = {
            "version": expected_version + 1,
            "state": new_state
        }
        return True, expected_version + 1

def load_state(workflow_id):
    """Simula a leitura do estado durável."""
    with STATE_LOCK:
        return DURABLE_STATE_STORE.get(workflow_id)

# --- Lógica do Workflow (Orquestração) ---

def run_workflow_orchestrator(workflow_id, initial_event_data, max_retries=3):
    """Orquestrador que carrega, executa e salva estado atomicamente."""
    
    # 1. Carregar estado inicial (ou criar)
    state_record = load_state(workflow_id)
    
    # Se não existe, inicia em versão 0
    if not state_record:
        state_record = {"version": 0, "state": {}}
    
    current_version = state_record["version"]
    current_state = state_record["state"]
    
    # Lógica de avanço de estado (simplificada para teste)
    if not current_state.get("step1_completed"):
        # Executa Step 1
        state_intermediate = {"step1_completed": True, "step2_completed": False}
        
        # 1. Grava o estado intermediário (Versão 1)
        success, new_version = atomic_update_state(workflow_id, state_intermediate, expected_version=current_version)
        if not success:
            # Falha de concorrência, deve re-ler e tentar novamente
            return run_workflow_orchestrator(workflow_id, initial_event_data, max_retries)
        return state_intermediate
        
    elif not current_state.get("step2_completed"):
        # Executa Step 2
        state_final = {"step1_completed": True, "step2_completed": True}
        
        # 2. Grava o estado final (Versão 2)
        success, new_version = atomic_update_state(workflow_id, state_final, expected_version=current_version)
        if not success:
            # Falha de concorrência, deve re-ler e tentar novamente
            return run_workflow_orchestrator(workflow_id, initial_event_data, max_retries)
        return state_final
    else:
        # Workflow concluído
        return current_state

# --- Testes ---

def test_zero_state_loss_on_failure():
    """Testa a retomada determinística após falha simulada na Step 1."""
    workflow_id = "wf_id_state_loss"
    
    # 1. Inicia o workflow (V0 -> V1)
    state_v1 = run_workflow_orchestrator(workflow_id, {"id": 1})
    assert state_v1["step1_completed"] is True
    
    # 2. Simula falha de gravação (timeout) após V1 ser estabelecido, mas antes de V2 ser salvo.
    # Para simular isso, forçamos o estado para V1 e testamos a retomada.
    DURABLE_STATE_STORE[workflow_id] = {"version": 1, "state": state_v1}
    
    # 3. Executa o orquestrador novamente (simulando re-execução do container)
    final_state = run_workflow_orchestrator(workflow_id, {"id": 1})
    
    # O orquestrador deve retomar do estado V1 e concluir em V2
    assert final_state is not None, "Workflow falhou na retomada após timeout de gravação."
    final_record = load_state(workflow_id)
    assert final_record["version"] == 2, "A retomada após falha de gravação não resultou na versão correta."
    print("\n✅ Teste de Recuperação de Timeout APROVADO: Retomada determinística após falha de persistência.")


def test_idempotency_on_duplicate_event():
    """
    Testa concorrência: dois eventos idênticos chegam. O estado deve ser atualizado APENAS UMA VEZ.
    """
    workflow_id = "wf_idempotency_test"
    with STATE_LOCK:
        DURABLE_STATE_STORE.pop(workflow_id, None)
    
    # Executa em threads para simular concorrência real
    t1 = Thread(target=run_workflow_orchestrator, args=(workflow_id, {"id": 2}))
    t2 = Thread(target=run_workflow_orchestrator, args=(workflow_id, {"id": 2}))
    
    t1.start()
    t2.start()
    
    t1.join()
    t2.join()
    
    final_record = load_state(workflow_id)
    # A idempotência garante que apenas uma transição de estado (V0 -> V1) ocorra, 
    # mesmo que ambas as threads tentem iniciar simultaneamente.
    assert final_record["version"] == 1, "Idempotência falhou: Múltiplas atualizações de estado foram registradas."
    print("\n✅ Teste de Idempotência APROVADO: Apenas uma transição de estado foi registrada sob concorrência.")

# Execução de testes (pytest detecta funções que começam com 'test_')