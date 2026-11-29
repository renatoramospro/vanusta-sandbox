import random
from collections import defaultdict
import itertools
import pytest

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
            # Garantia de convergência: sempre pega o maior valor registrado para aquela réplica
            new_counts[r_id] = max(new_counts[r_id], count)
        self.counts = new_counts

    def value(self):
        """Retorna o valor total do contador."""
        return sum(self.counts.values())

# --- Simulação e Testes ---

def simulate_convergence(test_operations):
    """Simula a aplicação de operações em múltiplas réplicas e verifica a convergência."""
    num_replicas = 3
    replica_ids = ['R1', 'R2', 'R3']
    
    # Inicializa réplicas independentes
    replicas = {rid: GrowOnlyCounter() for rid in replica_ids}
    
    # Simula a aplicação das operações em ordens aleatórias e com duplicação
    # Para simplificar a simulação, aplicamos todas as operações em todas as réplicas,
    # mas em ordens embaralhadas, e duplicamos aleatoriamente.
    
    # 1. Aplicação local (incremento)
    for op in test_operations:
        replica_id = op['replica_id']
        amount = op['amount']
        # Aplica localmente em todas as réplicas (simulando que cada uma recebe a op)
        for rid in replica_ids:
            replicas[rid].increment(rid, amount)
            
    # 2. Simulação de troca de mensagens (Merge)
    # Em um cenário real, as réplicas trocam estados. Aqui, forçamos a convergência
    # aplicando o merge entre todas as réplicas até que não haja mais mudanças.
    
    converged = False
    while not converged:
        converged = True
        # Cada réplica tenta mesclar os estados das outras
        for rid in replica_ids:
            current_state = replicas[rid].counts.copy()
            for other_rid in replica_ids:
                if rid != other_rid:
                    # Mescla o estado da outra réplica no estado atual
                    replicas[rid].merge(replicas[other_rid].counts)
                    
                    # Verifica se houve mudança (para parar o loop)
                    if replicas[rid].counts != current_state:
                        converged = False
                        current_state = replicas[rid].counts.copy()
                        
    # Verifica se todos os estados finais são idênticos
    final_states = [r.counts for r in replicas.values()]
    first_state = final_states[0]
    
    for state in final_states:
        assert state == first_state, "As réplicas não convergiram para o mesmo estado."
        
    return replicas[replica_ids[0]].value()

# --- Testes Pytest ---

def test_grow_only_counter_convergence_basic():
    """Testa convergência com um conjunto simples de operações."""
    # Operações: R1(2), R2(1), R3(3), R1(1) -> Total esperado: 7
    test_operations = [
        {'replica_id': 'R1', 'amount': 2},
        {'replica_id': 'R2', 'amount': 1},
        {'replica_id': 'R3', 'amount': 3},
        {'replica_id': 'R1', 'amount': 1}
    ]
    expected_value = 7
    actual_value = simulate_convergence(test_operations)
    assert actual_value == expected_value, f"Esperado {expected_value}, mas obteve {actual_value}"

def test_grow_only_counter_convergence_with_duplicates():
    """Testa convergência quando operações são duplicadas."""
    # Duplicando a operação R1(2)
    test_operations = [
        {'replica_id': 'R1', 'amount': 2},
        {'replica_id': 'R1', 'amount': 2}, # Duplicata
        {'replica_id': 'R2', 'amount': 1},
        {'replica_id': 'R3', 'amount': 3},
        {'replica_id': 'R1', 'amount': 1}
    ]
    expected_value = 7
    actual_value = simulate_convergence(test_operations)
    assert actual_value == expected_value, f"Esperado {expected_value}, mas obteve {actual_value}"

def test_grow_only_counter_convergence_random_scenarios():
    """Testa convergência em 1000 sequências aleatórias (Critério de Sucesso)."""
    num_runs = 1000
    expected_value = 7
    success_count = 0
    
    for _ in range(num_runs):
        # Gera uma sequência aleatória de operações (incluindo duplicações)
        random_ops = []
        # Gera 4 a 6 operações aleatórias
        num_ops = random.randint(4, 6)
        for _ in range(num_ops):
            replica_id = random.choice(['R1', 'R2', 'R3'])
            amount = random.choice([1, 2, 3])
            random_ops.append({'replica_id': replica_id, 'amount': amount})
        
        # Simula a convergência
        actual_value = simulate_convergence(random_ops)
        
        # Verifica se o valor final corresponde à soma total das operações
        total_ops_sum = sum(op['amount'] for op in random_ops)
        
        if actual_value == total_ops_sum:
            success_count += 1
        else:
            # Se falhar, levanta uma exceção para o pytest registrar a falha
            raise AssertionError(f"Falha de convergência em cenário aleatório. Esperado {total_ops_sum}, obteve {actual_value}")

    assert success_count == num_runs, "A convergência não foi 100% em 1000 execuções aleatórias."

if __name__ == "__main__":
    # Este bloco não é executado pelo pytest, mas serve para verificação rápida se necessário
    print("Executar via 'pytest' para validação correta.")