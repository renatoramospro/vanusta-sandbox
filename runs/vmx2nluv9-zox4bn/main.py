import random
from collections import defaultdict

class VectorClock:
    """Representa um Vector Clock."""
    def __init__(self, node_counts: dict):
        # node_counts: {node_id: counter_value}
        self.counts = node_counts

    def increment(self, node_id: int) -> 'VectorClock':
        """Incrementa o contador do nó especificado e retorna um novo VC."""
        new_counts = self.counts.copy()
        new_counts[node_id] = new_counts.get(node_id, 0) + 1
        return VectorClock(new_counts)

    def dominates(self, other: 'VectorClock') -> bool:
        """Verifica se este VC domina 'other' (causalidade: self >= other em todos os nós e > em pelo menos um)."""
        
        # CORREÇÃO: Iterar sobre a união de todas as chaves para garantir que todos os nós conhecidos sejam verificados.
        all_nodes = set(self.counts.keys()) | set(other.counts.keys())
        
        is_greater_or_equal = True
        is_strictly_greater = False
        
        for n in all_nodes:
            self_count = self.counts.get(n, 0)
            other_count = other.counts.get(n, 0)
            
            if self_count < other_count:
                # Condição de dominância falhou: self não é >= other em pelo menos um nó
                is_greater_or_equal = False
                break
            elif self_count > other_count:
                # Condição de estritamente maior satisfeita
                is_strictly_greater = True
        
        # Dominância causal requer: (self >= other em todos) E (self > other em pelo menos um)
        return is_greater_or_equal and is_strictly_greater

    def is_concurrent(self, other: 'VectorClock') -> bool:
        """Verifica se os VCs são mutuamente incomparáveis (concorrentes)."""
        # Concorrentes se NÃO domina e o outro TAMBÉM NÃO domina
        return not self.dominates(other) and not other.dominates(self)

def simulate_event_comparison(num_tests: int = 100) -> tuple[int, int]:
    """
    Simula comparações de eventos para testar a lógica de VC.
    Gera 50% causais e 50% concorrentes.
    Retorna (conflitos_detectados, total_testes).
    """
    nodes = [1, 2, 3, 4, 5]
    conflitos_detectados = 0
    
    for _ in range(num_tests):
        # 50% de chance de ser causal, 50% de ser concorrente
        if random.random() < 0.5:
            # Cenário Causal: Evento B é sucessor de A
            # Cria VC(A) e incrementa no nó 1, depois cria VC(B) a partir de A e incrementa no nó 2.
            vc_a = VectorClock({1: 1, 2: 0, 3: 0, 4: 0, 5: 0})
            vc_b = vc_a.increment(2)
            
            # Esperado: Causal (B domina A) -> is_concurrent deve ser False
            if vc_b.is_concurrent(vc_a):
                print("ERRO DE LÓGICA: Causal detectado como concorrente.")
            # else: print("Causal detectado corretamente.")
        else:
            # Cenário Concorrente: Eventos A e B gerados independentemente
            # VC(A) = {1: 1, 2: 0, 3: 0, 4: 0, 5: 0}
            # VC(B) = {1: 0, 2: 1, 3: 0, 4: 0, 5: 0}
            vc_a = VectorClock({1: 1, 2: 0, 3: 0, 4: 0, 5: 0})
            vc_b = VectorClock({1: 0, 2: 1, 3: 0, 4: 0, 5: 0})
            
            # Esperado: Concorrente -> is_concurrent deve ser True
            if vc_b.is_concurrent(vc_a):
                conflitos_detectados += 1
            # else: print("ERRO DE LÓGICA: Concorrente detectado como causal/igual.")

    total_tests = num_tests
    accuracy = (conflitos_detectados / total_tests) * 100 if total_tests > 0 else 0
    
    print("--- Resultado da Simulação de VC ---")
    print(f"Total de testes realizados: {total_tests}")
    print(f"Conflitos (concorrentes) detectados corretamente: {conflitos_detectados}")
    print(f"Taxa de detecção de conflitos: {accuracy:.2f}%")
    
    if accuracy >= 90:
        print("SUCESSO: A lógica de detecção de conflitos (concorrência) está correta.")
    else:
        print("FALHA: A lógica de detecção de conflitos precisa ser revisada.")
        
    return conflitos_detectados, total_tests

if __name__ == "__main__":
    # Executando com 100 testes para demonstrar a lógica corrigida
    simulate_event_comparison(num_tests=100)