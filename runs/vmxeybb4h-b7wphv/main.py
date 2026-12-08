import random
import math

def create_benign_graph_manual(n_nodes, density):
    """Cria um grafo aleatório G(N, p) usando apenas bibliotecas padrão."""
    adj_matrix = [[False] * n_nodes for _ in range(n_nodes)]
    edges = 0
    for i in range(n_nodes):
        for j in range(i + 1, n_nodes):
            if random.random() < density:
                adj_matrix[i][j] = adj_matrix[j][i] = True
                edges += 1
    return adj_matrix, edges

def attack_remove_synapse_manual(adj_matrix, edges):
    """Simula ataque de remoção de sinapse (remove uma aresta aleatória)."""
    if edges == 0:
        return adj_matrix, 0
    
    # Encontra uma aresta existente para remover
    edge_to_remove = None
    for i in range(len(adj_matrix)):
        for j in range(i + 1, len(adj_matrix)):
            if adj_matrix[i][j]:
                edge_to_remove = (i, j)
                break
        if edge_to_remove:
            break
            
    if edge_to_remove:
        i, j = edge_to_remove
        adj_matrix[i][j] = adj_matrix[j][i] = False
        return adj_matrix, edges - 1
    return adj_matrix, edges

def calculate_density_manual(n_nodes, edges):
    """Calcula a densidade do grafo: 2E / (N(N-1))."""
    if n_nodes <= 1:
        return 0.0
    return (2 * edges) / (n_nodes * (n_nodes - 1))

# --- Configuração do Experimento ---
N_NODES = 10
BENIGN_DENSITY = 0.4
ATTACK_THRESHOLD = 0.005 # Limiar de mudança de densidade para detecção

# 1. Estado Benigno
G_benign_matrix, E_benign = create_benign_graph_manual(N_NODES, BENIGN_DENSITY)
density_benign = calculate_density_manual(N_NODES, E_benign)

# 2. Estado de Ataque
G_attack_matrix, E_attack = attack_remove_synapse_manual(G_benign_matrix, E_benign)
density_attack = calculate_density_manual(N_NODES, E_attack)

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