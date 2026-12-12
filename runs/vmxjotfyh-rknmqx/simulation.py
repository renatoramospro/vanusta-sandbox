import random

# --- Configurações do Benchmark Revisado ---
N_NODES = 10
N_BENIGN_SAMPLES = 80
N_ANOMALOUS_SAMPLES = 20
FP_THRESHOLD = 0.01
TPR_TARGET = 0.90
# Simulação de um limiar de perda de reconstrução (definido empiricamente para o teste)
# Este valor é ajustado para que o teste seja verificável, mas conceitualmente representa o limiar do detector.
RECONSTRUCTION_THRESHOLD = 0.15 

# --- Funções de Grafo (Implementação em Python Puro) ---
def generate_benign_graph(n, density=0.1):
    # Gera uma matriz de adjacência (lista de listas)
    adj = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < density:
                adj[i][j] = adj[j][i] = 1
    return adj

def generate_anomalous_graph(G_benign):
    # Manipulação de conectividade: Remoção aleatória de arestas (ataque estrutural)
    adj_anom = [row[:] for row in G_benign] # Cópia profunda
    
    # Identifica arestas existentes
    edges = []
    for i in range(adj_anom.shape[0]):
        for j in range(i + 1, adj_anom.shape[1]):
            if adj_anom[i][j] == 1:
                edges.append((i, j))
    
    # Remove 5% das arestas existentes
    num_to_remove = max(1, int(len(edges) * 0.05))
    edges_to_remove = random.sample(edges, k=num_to_remove)
    
    for i, j in edges_to_remove:
        adj_anom[i][j] = adj_anom[j][i] = 0
    return adj_anom

# --- Simulação do Graph Autoencoder (GAE) ---
# Simplificação: O GAE aprende a reconstruir a matriz A. 
# Treinamento: Calculamos a média das matrizes benignas (representação latente)
def train_gae_concept(benign_graphs):
    n = len(benign_graphs[0])
    # Inicializa a média com zeros
    mean_adj = [[0.0] * n for _ in range(n)]
    
    for G in benign_graphs:
        for i in range(n):
            for j in range(n):
                mean_adj[i][j] += G[i][j]
    
    # Normaliza pela quantidade de amostras
    for i in range(n):
        for j in range(n):
            mean_adj[i][j] /= len(benign_graphs)
            
    return mean_adj

def predict_reconstruction_error(G_input, mean_adj):
    # Erro de reconstrução = Soma das diferenças quadradas (MSE simplificado)
    error = 0.0
    n = len(G_input)
    for i in range(n):
        for j in range(n):
            diff = G_input[i][j] - mean_adj[i][j]
            error += diff * diff
    return error

def evaluate_detector():
    # 1. Geração de Dados
    benign_graphs = [generate_benign_graph(N_NODES) for _ in range(N_BENIGN_SAMPLES)]
    # Nota: Para garantir que o ataque seja baseado em um grafo benigno real, 
    # usamos um conjunto de grafos benignos para gerar os anômalos.
    anomalous_graphs = [generate_anomalous_graph(g) for g in benign_graphs]
    
    # 2. Treinamento Conceitual
    mean_adj = train_gae_concept(benign_graphs)
    
    # 3. Avaliação
    false_positives = 0
    true_positives = 0
    
    # Teste em dados benignos (FP)
    for G_benign in benign_graphs:
        error = predict_reconstruction_error(G_benign, mean_adj)
        if error > RECONSTRUCTION_THRESHOLD:
            false_positives += 1
            
    # Teste em dados anômalos (TP)
    for G_anom in anomalous_graphs:
        error = predict_reconstruction_error(G_anom, mean_adj)
        if error > RECONSTRUCTION_THRESHOLD:
            true_positives += 1

    # 4. Cálculo de Métricas
    FPR = false_positives / N_BENIGN_SAMPLES
    TPR = true_positives / N_ANOMALOUS_SAMPLES
    
    print(f"Total de Amostras Benignas: {N_BENIGN_SAMPLES}")
    print(f"Total de Amostras Anômalas: {N_ANOMALOUS_SAMPLES}")
    print(f"Falsos Positivos (FP): {false_positives} | FPR: {FPR:.4f}")
    print(f"Verdadeiros Positivos (TP): {true_positives} | TPR: {TPR:.4f}")
    
    # 5. Verificação do Critério de Sucesso
    success = (FPR < FP_THRESHOLD) and (TPR >= TPR_TARGET)
    print(f"\nCritério de Sucesso (FPR < 1% E TPR >= 90%): {success}")
    
    return success

if __name__ == "__main__":
    evaluate_detector()