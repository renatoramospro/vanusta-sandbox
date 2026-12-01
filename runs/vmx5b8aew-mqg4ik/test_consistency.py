import json
from typing import Dict, Any

# Simulação de repositórios
# Repositório A (SQL-like): Forte consistência garantida na escrita
repo_a_state = {"user_id": 1, "balance": 100, "version": 1}
# Repositório B (NoSQL-like): Consistência eventual, mas simulamos o estado final após commit
repo_b_state = {"user_id": 1, "balance": 100, "version": 1}

def execute_distributed_write(data: Dict[str, Any]) -> bool:
    """Simula a execução de uma transação distribuída (ex: 2PC simplificado)."""
    print("Executando escrita distribuída...")
    # Em um cenário real, aqui haveria 2PC ou Sagas.
    # Assumimos sucesso para este teste de coerência.
    global repo_a_state, repo_b_state
    repo_a_state['balance'] = data['new_balance']
    repo_b_state['balance'] = data['new_balance']
    repo_a_state['version'] += 1
    repo_b_state['version'] += 1
    print("Escrita concluída em ambos os repositórios.")
    return True

def check_consistency(state_a: Dict[str, Any], state_b: Dict[str, Any]) -> bool:
    """Verifica a coerência usando comparação de dicionários (simulando diff)."""
    # Para consistência forte, os estados devem ser idênticos.
    return state_a == state_b

# --- Cenário de Teste ---
new_data = {"new_balance": 150}

# 1. Executar a escrita
success = execute_distributed_write(new_data)

if success:
    # 2. Verificar a consistência
    is_consistent = check_consistency(repo_a_state, repo_b_state)
    
    print("\n--- Resultado da Verificação ---")
    print(f"Estado Rep A: {repo_a_state}")
    print(f"Estado Rep B: {repo_b_state}")
    
    if is_consistent:
        print("✅ SUCESSO: Coerência de dados garantida entre repositórios.")
    else:
        print("❌ FALHA: Inconsistência detectada após escrita distribuída.")

# Teste de Contraexemplo (Simulação de falha de propagação)
print("\n--- Teste de Contraexemplo (Falha de Propagação) ---")
repo_a_fail = {"user_id": 2, "balance": 200, "version": 1}
repo_b_fail = {"user_id": 2, "balance": 150, "version": 1} # Estado incorreto
is_consistent_fail = check_consistency(repo_a_fail, repo_b_fail)

if not is_consistent_fail:
    print("✅ SUCESSO NO CONTRAEXEMPLO: A verificação detectou a inconsistência (200 != 150).")
else:
    print("❌ FALHA NO CONTRAEXEMPLO: A verificação falhou em detectar a inconsistência.")