import time
import random

# Simulação de um orquestrador durável (ex: Step Functions)
# Ele mantém o estado e gerencia a reexecução.
workflow_state = {"step1_completed": False, "step2_completed": False, "data": "initial_payload"}
MAX_RETRIES = 3

def step_one(state):
    """Simula a primeira função, que falhará intencionalmente."""
    print("--- Executando Step 1 ---")
    # Simula falha 100% das vezes para testar a resiliência
    if random.random() < 0.9:
        print("Step 1 FALHOU (Simulação de Crash/Timeout).")
        raise RuntimeError("Falha intencional na Step 1")
    
    state["step1_completed"] = True
    print("Step 1 SUCESSO.")
    return state

def step_two(state):
    """Simula a segunda função, que só deve rodar após Step 1 ser concluído."""
    print("--- Executando Step 2 ---")
    if not state["step1_completed"]:
        # Isso nunca deve acontecer em um orquestrador correto
        raise RuntimeError("Step 2 executado sem estado prévio válido.")
    
    state["step2_completed"] = True
    print("Step 2 SUCESSO.")
    return state

def run_workflow_with_retry(initial_state):
    state = initial_state.copy()
    retries = 0
    
    while not state["step2_completed"] and retries < MAX_RETRIES:
        try:
            # Tenta Step 1
            state = step_one(state)
            
            # Se Step 1 passou, tenta Step 2
            state = step_two(state)
            break # Workflow concluído com sucesso
            
        except RuntimeError as e:
            print(f"Tentativa {retries + 1} falhou: {e}")
            # O orquestrador durável salva o estado aqui antes de retentar
            retries += 1
            time.sleep(0.1) # Pequeno delay de backoff
    
    if state["step2_completed"]:
        print("\n✅ Workflow concluído com sucesso após possíveis retentativas.")
        return state
    else:
        print("\n❌ Workflow falhou após todas as tentativas.")
        return None

# Execução do experimento
final_state = run_workflow_with_retry(workflow_state)

if final_state and final_state["step2_completed"]:
    print(f"Estado Final Verificado: {final_state}")
else:
    print("Experimento falhou em garantir a conclusão do workflow.")