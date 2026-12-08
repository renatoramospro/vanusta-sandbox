import networkx as nx
import numpy as np

def create_benign_graph(n_nodes, density):
    """Cria um grafo aleatório com densidade controlada (estado benigno)."""
    return nx.gnp_random_graph(n_nodes, density)

def attack_remove_synapse(graph):
    """Simula ataque de remoção de sinapse (remove uma aresta aleatória)."""
    if not graph.edges:
        return graph
    # Remove uma aresta aleatória
    edge_to_remove = list(graph.edges())[np.random.randint(0, len(graph.edges()))]
    return graph.remove_edge(*edge_to_remove)

def calculate_density(graph):
    """Calcula a densidade do grafo."""
    return nx.density(graph)

# --- Configuração do Experimento ---
N_NODES = 10
BENIGN_DENSITY = 0.4
ATTACK_THRESHOLD = 0.005 # Limiar de mudança de densidade para detecção

# 1. Estado Benigno
G_benign = create_benign_graph(N_NODES, BENIGN_DENSITY)
density_benign = calculate_density(G_benign)

# 2. Estado de Ataque
G_attack = attack_remove_synapse(G_benign.copy())
density_attack = calculate_density(G_attack)

# 3. Detecção de Anomalia
# A anomalia é detectada se a mudança na densidade exceder o limiar
is_anomaly = abs(density_benign - density_attack) > ATTACK_THRESHOLD

# --- Resultado Observável ---
print(f"Densidade Benigna: {density_benign:.4f}")
print(f"Densidade Sob Ataque: {density_attack:.4f}")
print(f"Diferença Absoluta: {abs(density_benign - density_attack):.4f}")
print(f"Anomalia Detectada (Threshold={ATTACK_THRESHOLD}): {is_anomaly}")

# Verificação de sucesso (esperamos que seja True, pois a remoção altera a densidade)
assert is_anomaly == True