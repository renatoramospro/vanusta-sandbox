import networkx as nx
from typing import Dict, Set, List, Tuple

# --- Definições de Teste e IR ---
# Representação simplificada de uma IR: {var_id: {live_at_points}}
# Para este experimento, vamos simular um grafo de interferência diretamente.

# Caso de teste 1: Colorável com K=3 (Sucesso)
# A, B, C não interferem entre si. D interfere com A.
# Grafo: (A-D), (B), (C)
test_case_1_adj = {
    'A': {'D'},
    'B': set(),
    'C': set(),
    'D': {'A'}
}
K_1 = 3
expected_1 = True # Deve colorir sem spills

# Caso de teste 2: Não colorável com K=2 (Necessita Spill)
# A, B, C formam um ciclo (K3).
# Grafo: (A-B), (B-C), (C-A)
test_case_2_adj = {
    'A': {'B', 'C'},
    'B': {'A', 'C'},
    'C': {'A', 'B'}
}
K_2 = 2
expected_2 = False # Deve forçar spill

def build_graph(adj: Dict[str, Set[str]]) -> nx.Graph:
    """Constrói um grafo de interferência a partir de adjacência."""
    G = nx.Graph()
    for u, neighbors in adj.items():
        for v in neighbors:
            if v in adj:
                G.add_edge(u, v)
    # Garantir que todos os nós listados em adj estejam no grafo, mesmo isolados
    for node in adj:
        if not G.has_node(node):
            G.add_node(node)
    return G

def graph_coloring_allocator(G: nx.Graph, K: int) -> Tuple[Dict[str, int], bool]:
    """
    Tenta colorir o grafo com K cores (registradores).
    Retorna (atribuição, spill_necessario).
    """
    # Usamos o algoritmo de coloração de grafos do NetworkX (que é heurístico, mas serve para teste)
    try:
        coloring = nx.coloring.greedy_color(G, strategy="largest_first")
        # Verifica se o número de cores usadas é <= K
        num_colors_used = len(set(coloring.values()))
        
        if num_colors_used <= K:
            # Sucesso na coloração
            return coloring, False
        else:
            # Falha na coloração, spill necessário
            # Em um compilador real, aqui haveria a lógica de spill (escolher variável, gerar load/store)
            # Para este teste, apenas sinalizamos a necessidade de spill.
            return coloring, True
            
    except Exception as e:
        print(f"Erro durante a coloração: {e}")
        return {}, True

# --- Execução dos Testes ---
print("--- Executando Teste 1 (Colorável com K=3) ---")
G1 = build_graph(test_case_1_adj)
coloring1, spill1 = graph_coloring_allocator(G1, K_1)

print(f"Grafo 1: {test_case_1_adj}")
print(f"K={K_1}. Spill necessário: {spill1}. Atribuição: {coloring1}")
assert spill1 == expected_1, f"Teste 1 Falhou: Esperado {expected_1}, Obtido {spill1}"
print("Teste 1 APROVADO.")

print("\n--- Executando Teste 2 (Não colorável com K=2) ---")
G2 = build_graph(test_case_2_adj)
coloring2, spill2 = graph_coloring_allocator(G2, K_2)

print(f"Grafo 2: {test_case_2_adj}")
print(f"K={K_2}. Spill necessário: {spill2}. Atribuição: {coloring2}")
assert spill2 == expected_2, f"Teste 2 Falhou: Esperado {expected_2}, Obtido {spill2}"
print("Teste 2 APROVADO.")

print("\nTodos os testes de conceito passaram.")