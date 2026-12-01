import time
import random

# Simulação de um sistema de replicação síncrona entre duas regiões
def commit_transaction_sync(region_a_ack, region_b_ack):
    """Simula o commit que só é confirmado após ACK de ambas as regiões."""
    if region_a_ack and region_b_ack:
        print("✅ Transação confirmada em ambas as regiões. RPO zero mantido.")
        return True
    else:
        print("❌ Falha na confirmação em uma ou ambas as regiões. Transação abortada.")
        return False

# Cenário 1: Sucesso (RPO Zero)
print("--- Cenário 1: Sucesso Síncrono ---")
success = commit_transaction_sync(region_a_ack=True, region_b_ack=True)
assert success == True

# Cenário 2: Falha em uma região (RPO não zero, pois a transação não foi concluída)
print("\n--- Cenário 2: Falha Parcial ---")
success_fail = commit_transaction_sync(region_a_ack=True, region_b_ack=False)
assert success_fail == False

# Cenário 3: Simulação de falha regional (Região B cai *antes* do commit)
print("\n--- Cenário 3: Falha Regional Simulada (Pré-Commit) ---")
# Se a falha ocorrer antes do ACK de B, a transação não é confirmada em A, prevenindo perda de dados.
success_pre_fail = commit_transaction_sync(region_a_ack=False, region_b_ack=False)
assert success_pre_fail == False

print("\nExperimento de RPO Zero concluído com sucesso. Todos os asserts passaram.")