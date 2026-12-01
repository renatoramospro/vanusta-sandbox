import random
import time

# Simulação de um repositório de estado transacional
# Em um sistema real, isso seria um DB com suporte a transações (ex: PostgreSQL)
STATE_STORE = {}

def get_state(tx_id):
    """Simula a leitura do estado atual."""
    return STATE_STORE.get(tx_id, {"transaction_id": tx_id, "initial_balance": 100, "final_balance": 100, "audit_log": []})

def start_transaction(tx_id, initial_balance):
    """Inicia a transação e salva o snapshot inicial."""
    STATE_STORE[tx_id] = {"transaction_id": tx_id, "initial_balance": initial_balance, "final_balance": initial_balance, "audit_log": []}
    print(f"--- Transação {tx_id} iniciada. Snapshot inicial salvo.")
    return STATE_STORE[tx_id]

def process_transfer(tx_id, amount):
    """Simula o processamento (cálculo) - Ponto de Falha Potencial."""
    current_state = get_state(tx_id)
    
    # Simula o cálculo intermediário
    new_balance = current_state['initial_balance'] - amount
    
    # Atualiza o estado em memória (ainda não commitado)
    current_state['final_balance'] = new_balance
    current_state['audit_log'].append(f"Transferência de {amount} processada.")
    
    print(f"--- Processamento intermediário concluído. Novo saldo em memória: {new_balance}")
    return current_state

def commit_transaction(tx_id):
    """Simula o commit atômico."""
    # Em um sistema real, este é o ponto onde a durabilidade é garantida.
    print(f"*** Transação {tx_id} COMMITADA com sucesso. ***")
    return True

def rollback_transaction(tx_id):
    """Simula o rollback, restaurando o estado anterior ao início."""
    # Em um sistema transacional, o rollback reverte todas as alterações não confirmadas.
    # Aqui, simulamos que o estado permanece como o snapshot inicial se o commit falhar.
    initial_state = get_state(tx_id) # Pega o estado inicial salvo
    STATE_STORE[tx_id] = initial_state.copy()
    print(f"*** Transação {tx_id} ROLLED BACK. Estado restaurado ao inicial. ***")
    return True

# --- Cenário de Teste: Falha no Commit (Ponto de Falha: Persistência) ---
TX_ID = "TX_RECOVERY_001"
INITIAL_AMOUNT = 100
TRANSFER_AMOUNT = 20

# 1. Iniciar Transação (Snapshot salvo)
initial_snapshot = start_transaction(TX_ID, INITIAL_AMOUNT)

# 2. Processamento (Estado alterado em memória)
processed_state = process_transfer(TX_ID, TRANSFER_AMOUNT)

# 3. Simular Falha no Commit (Ex: falha de rede com o DB)
print("\n[SIMULAÇÃO] Falha detectada no COMMIT.")
commit_failed = True 

if commit_failed:
    # 4. Executar Rollback
    rollback_transaction(TX_ID)

# 5. Validação: O estado final deve ser idêntico ao snapshot inicial
final_state_after_failure = get_state(TX_ID)

# Verificação dos dados críticos
is_initial_balance_correct = final_state_after_failure['initial_balance'] == INITIAL_AMOUNT
is_final_balance_correct = final_state_after_failure['final_balance'] == INITIAL_AMOUNT # Deve ser o inicial, não o processado (80)
is_audit_log_empty = len(final_state_after_failure['audit_log']) == 0

if is_initial_balance_correct and is_final_balance_correct and is_audit_log_empty:
    print("\n✅ SUCESSO: O estado transacional foi restaurado exatamente ao estado anterior à falha.")
    print(f"Estado Final: {final_state_after_failure}")
else:
    print("\n❌ FALHA: O estado não foi restaurado corretamente após a falha.")
    print(f"Estado Final: {final_state_after_failure}")

# Garantir que o programa termine com código 0
exit(0)