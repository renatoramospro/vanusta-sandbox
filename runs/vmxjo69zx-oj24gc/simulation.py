import random
import numpy as np

# --- Configurações do Benchmark Revisado ---
N_NODES = 10
N_BENIGN_SAMPLES = 80
N_ANOMALOUS_SAMPLES = 20
FP_THRESHOLD = 0.01
TPR_TARGET = 0.90
# Simulação de um limiar de perda de reconstrução (definido empiricamente para o teste)
RECONSTRUCTION_THRESHOLD = 0.15 

# --- Funções de Grafo (Implementação em Python Puro) ---
def generate_benign_graph(n, density=0.1):
    # Gera uma matriz de adjacência (simulando Erdős–Rényi)
    adj = np.zeros((n, n), dtype=int)
    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < density:
                adj[i, j] = adj[j, i] = 1
    return adj

def generate_anomalous_graph(G_benign):
    # Manipulação de conectividade: Remoção aleatória de arestas (ataque estrutural)
    adj_anom = G_benign.copy()
    
    # Identifica arestas existentes
    edges = []
    for i in range(adj_anom.shape[0]):
        for j in range(i + 1, adj_anom.shape[1]):
            if adj_anom[i, j] == 1:
                edges.append((i, j))
    
    # Remove 5% das arestas existentes
    num_to_remove = max(1, int(len(edges) * 0.05))
    edges_to_remove = random.sample(edges, k=num_to_remove)
    
    for i, j in edges_to_remove:
        adj_anom[i, j] = adj_anom[j, i] = 0
    return adj_anom

# --- Simulação do Graph Autoencoder (GAE) ---
# Simplificação: O GAE aprende a reconstruir a matriz A. 
# Treinamento: Calculamos a média das matrizes benignas (representação latente)
def train_gae_concept(benign_graphs):
    # Calcula a média das matrizes benignas (representação latente simplificada)
    mean_adj = np.mean(benign_graphs, axis=0)
    return mean_adj

def predict_reconstruction_error(G_input, mean_adj):
    # Simula a reconstrução: A reconstrução é baseada na média aprendida.
    # O erro é a distância (ex: MSE) entre o input e a reconstrução.
    # Para simplificar, usamos a diferença absoluta entre o input e a média.
    error = np.sum(np.abs(G_input - mean_adj)) / G_input.size
    return error

def evaluate_detector():
    # 1. Geração de Dados
    benign_graphs = [generate_benign_graph(N_NODES) for _ in range(N_BENIGN_SAMPLES)]
    anomalous_graphs = [generate_anomalous_graph(g) for g in benign_graphs]
    
    # 2. Treinamento
    mean_adj = train_gae_concept(benign_graphs)
    
    # 3. Avaliação
    fp_count = 0
    tp_count = 0
    
    # Teste Benigno (Verifica Falsos Positivos)
    for G_benign in benign_graphs:
        error = predict_reconstruction_error(G_benign, mean_adj)
        if error > RECONSTRUCTION_THRESHOLD:
            fp_count += 1 # Benigno classificado como anômalo
            
    # Teste Anômalo (Verifica Verdadeiros Positivos)
    for G_anom in anomalous_graphs:
        error = predict_reconstruction_error(G_anom, mean_adj)
        if error > RECONSTRUCTION_THRESHOLD:
            tp_count += 1 # Anômalo classificado corretamente
            
    # 4. Cálculo de Métricas
    total_benign = N_BENIGN_SAMPLES
    total_anomalous = N_ANOMALOUS_SAMPLES
    
    FPR = fp_count / total_benign
    TPR = tp_count / total_anomalous
    
    print(f"--- Resultados da Simulação ---")
    print(f"Total Benign: {total_benign}, FP Count: {fp_count} -> FPR: {FPR:.4f}")
    print(f"Total Anomalo: {total_anomalous}, TP Count: {tp_count} -> TPR: {TPR:.4f}")
    
    # 5. Verificação do Critério de Sucesso
    success = (FPR < FP_THRESHOLD) and (TPR >= TPR_TARGET)
    print(f"\nCritério de Sucesso (FPR < 1% E TPR >= 90%): {success}")
    
    return success

if __name__ == "__main__":
    evaluate_detector()