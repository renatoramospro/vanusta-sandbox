import time
import random

# Simulação de um estado distribuído
class Node:
    def __init__(self, node_id):
        self.id = node_id
        self.state = 0  # Estado inicial
        self.is_up = True

    def receive_update(self, new_state):
        # Em um sistema real, isso seria mediado pelo consenso (Raft)
        self.state = new_state
        print(f"Node {self.id}: Estado atualizado para {self.state}")

def simulate_network_failure(nodes, failure_type="node_down"):
    """Simula uma falha de nó ou rede."""
    if failure_type == "node_down" and nodes:
        node_to_fail = nodes[0]
        node_to_fail.is_up = False
        print(f"\n--- FALHA SIMULADA: Nó {node_to_fail.id} caiu. ---")
        return node_to_fail
    return None

def check_convergence(nodes):
    """Verifica se todos os nós estão no mesmo estado e ativos."""
    active_states = [n.state for n in nodes if n.is_up]
    if not active_states:
        return False, "Nenhum nó ativo."
    
    first_state = active_states[0]
    is_consistent = all(state == first_state for state in active_states)
    
    if not is_consistent:
        divergent_states = set(active_states)
        return False, f"Divergência detectada: {divergent_states}"
    
    return True, "Consistência alcançada."

# --- Cenário de Teste ---
nodes = [Node(1), Node(2), Node(3)]
print("Estado Inicial:", [n.state for n in nodes])

# 1. Aplicação de uma operação (que exigiria consenso)
new_operation_state = 10
print("\nAplicando operação (simulando consenso)...")
for node in nodes:
    if node.is_up:
        node.receive_update(new_operation_state)

# 2. Simulação de Falha
failed_node = simulate_network_failure(nodes, "node_down")

# 3. Verificação de Consistência Durante a Falha
consistent_during_failure, msg = check_convergence(nodes)
print(f"Verificação durante falha: {consistent_during_failure} - {msg}")

# 4. Resolução da Falha (Nó volta ao ar e sincroniza)
if failed_node:
    failed_node.is_up = True
    print(f"\n--- FALHA RESOLVIDA: Nó {failed_node.id} voltou ao ar e sincronizou. ---")
    # Simulação de sincronização (o nó recuperado recebe o estado atual do líder/quorum)
    failed_node.receive_update(new_operation_state)

# 5. Verificação Final de Consistência
consistent_final, msg_final = check_convergence(nodes)
print(f"Verificação Final: {consistent_final} - {msg_final}")

# Assert para garantir que o cenário básico de recuperação funcionou
assert consistent_final == True