import networkx as nx
import numpy as np
import random

# --- Configurações do Benchmark Simplificado ---
N_NODES = 10
N_SAMPLES = 100  # Total de amostras (Benignas + Anômalas)
BENIGN_RATIO = 0.8
FP_THRESHOLD = 0.01
TPR_TARGET = 0.90

# --- 1. Geração de Grafos ---
def generate_benign_graph(n):
    # Grafo aleatório com densidade baixa (simulando conectividade neuromórfica)
    p = 0.1
    G = nx.erdos_renyi_graph(n, p)
    return G

def generate_anomalous_graph(G_benign):
    # Manipulação de conectividade: Remoção aleatória de arestas (ataque estrutural)
    edges_to_remove = random.sample(list(G_benign.edges()), k=max(1, int(len(G_benign.edges()) * 0.05)))
    G_anom = G_benign.copy()
    G_anom.remove_edges_from(edges_to_remove)
    return G_anom

# --- 2. Simulação do Graph Autoencoder (GAE) ---
# Simplificação: O GAE aprende a probabilidade de arestas (adjacência)
# Treinamento: O modelo aprende a reconstruir a matriz de adjacência (A)
def train_gae_concept(benign_graphs):
    # Em um cenário real, o GAE aprende os pesos de reconstrução.
    # Aqui, simulamos que o modelo aprende a estrutura média benigna.
    adj_matrices = []
    for G in benign_graphs:
        A = nx.adjacency_matrix(G).todense()
        adj_matrices.append(A)
    
    # Simulação do "conhecimento" do modelo: média das matrizes benignas
    mean_A = np.mean(adj_matrices, axis=0)
    return mean_A

def reconstruct_and_score(A_input, mean_A):
    # Simulação de reconstrução: a saída é a média aprendida
    A_reconstructed = mean_A
    # Perda de reconstrução (simplesmente a diferença quadrática média)
    loss = np.sum((A_input - A_reconstructed)**2)
    return loss

# --- 3. Avaliação ---
def evaluate_detector(mean_A):
    benign_graphs = [generate_benign_graph(N_NODES) for _ in range(int(N_SAMPLES * BENIGN_RATIO))]
    anomalous_graphs = [generate_anomalous_graph(generate_benign_graph(N_NODES)) for _ in range(int(N_SAMPLES * (1 - BENIGN_RATIO)))]
    
    # Treinamento
    mean_A = train_gae_concept(benign_graphs)
    
    # Teste Benigno
    benign_losses = [reconstruct_and_score(nx.adjacency_matrix(G).todense(), mean_A) for G in benign_graphs]
    # Teste Anômalo
    anomalous_losses = [reconstruct_and_score(nx.adjacency_matrix(G).todense(), mean_A) for G in anomalous_graphs]
    
    # Definir limiar (threshold) baseado na distribuição benigna (ex: 99.5% do benigno)
    threshold = np.percentile(benign_losses, 99.5)
    
    # Classificação
    TP = sum(1 for loss in anomalous_losses if loss > threshold)
    FN = sum(1 for loss in anomalous_losses if loss <= threshold)
    FP = sum(1 for loss in benign_losses if loss > threshold)
    TN = sum(1 for loss in benign_losses if loss <= threshold)
    
    # Métricas
    TPR = TP / (TP + FN) if (TP + FN) > 0 else 0
    FPR = FP / (FP + TN) if (FP + TN) > 0 else 0
    
    print(f"--- Resultados da Simulação ---")
    print(f"Total de Amostras: {N_SAMPLES}")
    print(f"Limiar de Detecção (Loss): {threshold:.4f}")
    print(f"Taxa de Falsos Positivos (FPR): {FPR:.4f}")
    print(f"Taxa de Verdadeiros Positivos (TPR): {TPR:.4f}")
    
    # Critério de Sucesso
    success = (FPR < FP_THRESHOLD) and (TPR >= TPR_TARGET)
    print(f"\nCritério de Sucesso (FPR < 1% E TPR >= 90%): {success}")
    
    return success

if __name__ == "__main__":
    # Nota: A dependência networkx é necessária para a simulação de grafos.
    # Em um ambiente de execução real, esta dependência deve ser tratada.
    try:
        evaluate_detector(None)
    except ImportError:
        print("ERRO: A biblioteca 'networkx' é necessária para este experimento. Instale com 'pip install networkx'.")
        exit(1)
