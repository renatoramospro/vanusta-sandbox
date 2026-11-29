import random
from collections import defaultdict
import itertools

# --- Implementação do CRDT Grow-Only Counter ---
class GrowOnlyCounter:
    """Armazena contadores por réplica para garantir convergência."""
    def __init__(self):
        # {replica_id: count}
        self.counts = defaultdict(int)

    def increment(self, replica_id, amount=1):
        """Operação local: incrementa o contador da réplica."""
        self.counts[replica_id] += amount
        return self.counts.copy()

    def merge(self, other_counts):
        """Operação de fusão: pega o máximo de cada réplica."""
        new_counts = self.counts.copy()
        for r_id, count in other_counts.items():
            new_counts[r_id] = max(new_counts[r_id], count)
        self.counts = new_counts
        return self.counts.copy()

    def value(self):
        """Valor total do contador."""
        return sum(self.counts.values())

# --- Simulação de Convergência ---
def simulate_convergence(operations, num_replicas=3):
    """Simula réplicas recebendo operações em ordens aleatórias e com duplicação."""
    
    # Inicializa réplicas com cópias do CRDT
    replicas = [GrowOnlyCounter() for _ in range(num_replicas)]
    replica_ids = [f"R{i}" for i in range(num_replicas)]
    
    # 1. Aplica operações locais (simulando a geração de estado)
    # Cada operação gera um novo estado de contagem para a réplica que a gerou
    generated_states = {}
    for op in operations:
        replica_id = op['replica_id']
        amount = op['amount']
        # Simula a operação local e armazena o estado resultante
        state = replicas[replica_id].increment(replica_id, amount)
        generated_states[replica_id] = state

    # 2. Simula a distribuição de mensagens (ordem aleatória e duplicação)
    # Criamos uma lista de mensagens a serem distribuídas, incluindo duplicatas
    messages_to_distribute = []
    for r_id, state in generated_states.items():
        # Duplicar cada mensagem 1 a 3 vezes (para testar robustez)
        num_duplicates = random.randint(1, 3)
        for _ in range(num_duplicates):
            messages_to_distribute.append(state)

    # Embaralha a ordem de entrega
    random.shuffle(messages_to_distribute)

    # 3. Aplica as mensagens em todas as réplicas (simulando atraso/interleaving)
    for state_to_apply in messages_to_distribute:
        for replica in replicas:
            replica.merge(state_to_apply)
            
    # 4. Verifica a convergência
    final_values = [r.value() for r in replicas]
    
    # Verifica se todos os valores são iguais
    is_converged = all(v == final_values[0] for v in final_values)
    
    return is_converged, final_values

# --- Teste Principal ---
if __name__ == "__main__":
    # Cenário de teste: 3 réplicas, 4 operações (R0, R1, R2, R0)
    # O conjunto de operações é fixo, mas a ordem de recebimento é aleatória.
    test_operations = [
        {'replica_id': 'R0', 'amount': 2},
        {'replica_id': 'R1', 'amount': 1},
        {'replica_id': 'R2', 'amount': 3},
        {'replica_id': 'R0', 'amount': 1}
    ]
    
    # Executa a simulação várias vezes para provar robustez contra aleatoriedade
    num_runs = 100
    success_count = 0
    
    for _ in range(num_runs):
        converged, values = simulate_convergence(test_operations)
        if converged:
            success_count += 1
            
    print(f"--- Teste de Convergência Grow-Only Counter ({num_runs} runs) ---")
    print(f"Total de execuções: {num_runs}")
    print(f"Execuções convergidas: {success_count}")
    
    # O valor esperado é a soma total das operações: 2 + 1 + 3 + 1 = 7
    expected_value = 7
    
    if success_count == num_runs:
        print(f"SUCESSO: Convergência alcançada em 100% dos testes. Estado final esperado: {expected_value}")
    else:
        print(f"FALHA: Convergência falhou em {num_runs - success_count} execuções.")
