from typing import Dict, Set, List, Tuple

# --- Implementação Manual de Grafo e Coloração (Sem NetworkX) ---

def build_graph_adj(adj: Dict[str, Set[str]]) -> Dict[str, Set[str]]:
    """Retorna a representação de adjacência do grafo."""
    return adj

def greedy_graph_coloring(adj: Dict[str, Set[str]], K: int) -> Tuple[Dict[str, int], bool]:
    """
    Implementa o algoritmo guloso de coloração de grafos.
    Retorna (atribuição, spill_necessario).
    """
    nodes = list(adj.keys())
    coloring: Dict[str, int] = {}
    
    # Ordenação (simples, para consistência, embora a ordem afete o resultado guloso)
    # Em um compilador real, a ordem seria baseada em heurísticas (e.g., grau descendente)
    nodes.sort() 
    
    for node in nodes:
        # Conjunto de cores usadas pelos vizinhos do nó atual
        neighbor_colors: Set[int] = set()
        for neighbor in adj.get(node, set()):
            if neighbor in coloring:
                neighbor_colors.add(coloring[neighbor])
        
        # Encontrar a menor cor disponível (0, 1, 2, ...)
        color = 0
        while color in neighbor_colors:
            color += 1
            
        coloring[node] = color
        
        # Verificação de estouro de registradores (K cores disponíveis: 0 a K-1)
        if color >= K:
            # O nó requer uma cor >= K, portanto, spill é necessário
            return coloring, True
            
    # Se todos foram coloridos com cores < K
    return coloring, False

# --- Definições de Teste e IR ---
# Caso de teste 1: Colorável com K=3 (Sucesso)
# Grafo: (A-D), (B), (C)
test_case_1_adj = {
    'A': {'D'},
    'B': set(),
    'C': set(),
    'D': {'A'}
}
K_1 = 3
expected_1 = False # Deve colorir sem spills (cores 0, 1, 2 usadas)

# Caso de teste 2: Não colorável com K=2 (Necessita Spill)
# Grafo: (A-B), (B-C), (C-A) - K3
test_case_2_adj = {
    'A': {'B', 'C'},
    'B': {'A', 'C'},
    'C': {'A', 'B'}
}
K_2 = 2
expected_2 = True # Deve forçar spill (requer 3 cores, mas K=2)

# --- Execução dos Testes ---
print("--- Executando Teste 1 (Colorável com K=3) ---")
coloring1, spill1 = greedy_graph_coloring(test_case_1_adj, K_1)

print(f"Grafo 1: {test_case_1_adj}")
print(f"K={K_1}. Spill necessário: {spill1}. Atribuição: {coloring1}")
assert spill1 == expected_1, f"Teste 1 Falhou: Esperado {expected_1}, Obtido {spill1}"
print("Teste 1 APROVADO.")

print("\n--- Executando Teste 2 (Não colorável com K=2) ---")
coloring2, spill2 = greedy_graph_coloring(test_case_2_adj, K_2)

print(f"Grafo 2: {test_case_2_adj}")
print(f"K={K_2}. Spill necessário: {spill2}. Atribuição: {coloring2}")
assert spill2 == expected_2, f"Teste 2 Falhou: Esperado {expected_2}, Obtido {spill2}"
print("Teste 2 APROVADO.")

print("\nTodos os testes de conceito passaram.")