import pytest
import copy # Importar copy para deepcopy

# Simulação de um repositório de estado transacional
STATE_STORE = {}

def get_state(tx_id):
    """Simula a leitura do estado atual."""
    # Retorna um dicionário cópia para evitar modificações indevidas fora do controle
    # Usamos deepcopy aqui para garantir que a leitura não seja contaminada por referências externas
    return copy.deepcopy(STATE_STORE.get(tx_id, {"transaction_id": tx_id, "initial_balance": 100, "final_balance": 100, "audit_log": []}))

def start_transaction(tx_id, initial_balance):
    """Inicia a transação e salva o snapshot inicial."""
    snapshot = {
        "transaction_id": tx_id, 
        "initial_balance": initial_balance, 
        "final_balance": initial_balance, 
        "audit_log": []
    }
    # Salva uma cópia profunda do snapshot
    STATE_STORE[tx_id] = copy.deepcopy(snapshot)
    print(f"--- Transação {tx_id} iniciada. Snapshot inicial salvo.")
    return copy.deepcopy(snapshot)

def process_transfer(tx_id, amount):
    """Simula o processamento (cálculo) - Ponto de Falha Potencial."""
    # Obtém o estado atual (que é uma cópia profunda)
    current_state = get_state(tx_id)
    
    # Simula o cálculo intermediário
    new_balance = current_state['initial_balance'] - amount
    
    # Atualiza o estado em memória (ainda não commitado)
    current_state['final_balance'] = new_balance
    # Mutação na lista interna do estado em memória
    current_state['audit_log'].append(f'Transferência de {amount} processada.')
    
    # IMPORTANTE: Atualiza o STATE_STORE com a versão modificada (simulando estado em memória antes do commit)
    STATE_STORE[tx_id] = copy.deepcopy(current_state)
    
    return copy.deepcopy(current_state)

def rollback_transaction(tx_id, snapshot):
    """Restaura o estado exatamente ao snapshot inicial."""
    # CORREÇÃO FINAL: Restaura o dicionário inteiro do estado para uma cópia profunda do snapshot
    STATE_STORE[tx_id] = copy.deepcopy(snapshot)
    print(f"*** Transação {tx_id} ROLLED BACK. Estado restaurado ao inicial. ***")

def test_transaction_recovery():
    TX_ID = 'TX_RECOVERY_001'
    INITIAL_AMOUNT = 100
    TRANSFER_AMOUNT = 20
    
    # 1. Iniciar Transação e obter Snapshot
    initial_snapshot = start_transaction(TX_ID, INITIAL_AMOUNT)
    
    # 2. Processamento (Estado alterado em memória)
    processed_state = process_transfer(TX_ID, TRANSFER_AMOUNT)
    
    # 3. Simular Falha no Commit
    print("\n[SIMULAÇÃO] Falha detectada no COMMIT.")
    commit_failed = True 

    if commit_failed:
        # 4. Executar Rollback usando o snapshot
        rollback_transaction(TX_ID, initial_snapshot)

    # 5. Validação: O estado final deve ser idêntico ao snapshot inicial
    final_state_after_failure = get_state(TX_ID)

    # Verificação dos dados críticos: deve ser idêntico ao snapshot inicial
    assert final_state_after_failure['transaction_id'] == initial_snapshot['transaction_id']
    assert final_state_after_failure['initial_balance'] == initial_snapshot['initial_balance']
    # CRÍTICO: O estado final deve ser o inicial, não o processado (80)
    assert final_state_after_failure['final_balance'] == initial_snapshot['final_balance'] 
    # CRÍTICO: O log de auditoria deve estar vazio após rollback
    assert len(final_state_after_failure['audit_log']) == 0

    print("\n✅ SUCESSO: O estado transacional foi restaurado exatamente ao estado anterior à falha.")
    print(f"Estado Final Restaurado: {final_state_after_failure}")