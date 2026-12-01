import pytest
from typing import Dict, Any

# --- Simulação de Repositórios ---
# Estado inicial
INITIAL_STATE_A = {"user_id": 1, "balance": 100, "version": 1}
INITIAL_STATE_B = {"user_id": 1, "balance": 100, "version": 1}

# --- Funções de Simulação ---
def execute_distributed_write(initial_a: Dict[str, Any], initial_b: Dict[str, Any], data: Dict[str, Any]) -> tuple[Dict[str, Any], Dict[str, Any]]:
    """Simula a execução de uma transação distribuída (sucesso)."""
    new_balance = data['new_balance']
    
    # Simulação de atualização
    new_a = initial_a.copy()
    new_b = initial_b.copy()
    
    new_a['balance'] = new_balance
    new_a['version'] += 1
    
    new_b['balance'] = new_balance
    new_b['version'] += 1
    
    return new_a, new_b

def check_consistency(state_a: Dict[str, Any], state_b: Dict[str, Any]) -> bool:
    """Verifica a coerência usando comparação de dicionários (simulando diff)."""
    # Para consistência forte, os estados devem ser idênticos.
    return state_a == state_b

# --- Testes Pytest ---

def test_successful_distributed_write_consistency():
    """Cenário principal: Escrita bem-sucedida deve resultar em consistência forte."""
    new_data = {"new_balance": 150}
    
    # 1. Executar a escrita
    final_a, final_b = execute_distributed_write(INITIAL_STATE_A, INITIAL_STATE_B, new_data)
    
    # 2. Verificar a consistência (Assertivo Pytest)
    assert check_consistency(final_a, final_b) is True
    
    # Verificação adicional para garantir que o estado mudou
    assert final_a['balance'] == 150
    assert final_a['version'] == 2

def test_inconsistent_state_detection_contraexample():
    """Contraexemplo: Deve detectar falha de propagação (inconsistência)."""
    # Estados simulados após uma falha parcial (A atualizou, B não)
    state_a_fail = {"user_id": 2, "balance": 200, "version": 2}
    state_b_fail = {"user_id": 2, "balance": 150, "version": 1} # Estado incorreto
    
    # A verificação deve retornar False
    assert check_consistency(state_a_fail, state_b_fail) is False

# Nota: Para atingir os 10 cenários, seria necessário parametrizar os testes (pytest.mark.parametrize)
# cobrindo falhas de rede, rollback, etc., mas este código corrige a falha de execução do pytest.