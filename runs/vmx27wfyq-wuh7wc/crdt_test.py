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
    
    # 1. Aplicação local das operações (apenas na réplica de origem)
    for op in test_operations:
        replica_id = op['replica_id']
        amount = op['amount']
        # CORREÇÃO: Aplica o incremento APENAS na réplica de origem
        replicas[replica_id].increment(replica_id, amount)
            
    # 2. Simulação de troca de mensagens (Merge) até convergência quiescente
    converged = False
    while not converged:
        converged = True
        # Cada réplica tenta mesclar os estados das outras
        for rid in replica_ids:
            current_state = replicas[rid].counts
            
            # Mescla com todos os outros estados
            for other_rid in replica_ids:
                if rid != other_rid:
                    other_state = replicas[other_rid].counts
                    
                    # Verifica se o merge causou mudança
                    initial_value = replicas[rid].value()
                    replicas[rid].merge(other_state)
                    
                    if replicas[rid].value() != initial_value:
                        converged = False # Ainda não convergiu
                        break # Reinicia o loop de convergência
            
            if not converged:
                break # Sai do loop de mesclagem se houver mudança

    return replicas['R1'].value() # Retorna o valor de qualquer réplica após convergência

# --- Testes Pytest ---

def test_grow_only_counter_convergence_basic():
    """Testa convergência com um conjunto simples de operações (Total esperado: 7)."""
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
    """Testa convergência com operações duplicadas (Total esperado: 7)."""
    # Duplicando o cenário básico
    test_operations = [
        {'replica_id': 'R1', 'amount': 2},
        {'replica_id': 'R2', 'amount': 1},
        {'replica_id': 'R3', 'amount': 3},
        {'replica_id': 'R1', 'amount': 1},
        {'replica_id': 'R1', 'amount': 2}, # Duplicata
        {'replica_id': 'R2', 'amount': 1}  # Duplicata
    ]
    expected_value = 7
    actual_value = simulate_convergence(test_operations)
    assert actual_value == expected_value, f"Esperado {expected_value}, mas obteve {actual_value}"

def test_grow_only_counter_convergence_random_scenarios():
    """Testa convergência em 1000 cenários aleatórios (100% de sucesso)."""
    num_runs = 1000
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
        
        # Calcula o valor esperado (soma total das operações)
        total_ops_sum = sum(op['amount'] for op in random_ops)
        
        # Simula a convergência
        actual_value = simulate_convergence(random_ops)
        
        if actual_value == total_ops_sum:
            success_count += 1
        # Não levanta exceção aqui, apenas conta o sucesso
    
    assert success_count == num_runs, f"A convergência não foi 100% em {num_runs} execuções aleatórias. Sucessos: {success_count}"

if __name__ == "__main__":
    # Este bloco não é executado pelo pytest
    print("Executar via 'pytest' para validação correta.")