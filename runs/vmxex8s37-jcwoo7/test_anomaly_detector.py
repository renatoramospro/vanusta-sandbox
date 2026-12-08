import numpy as np
import time
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_squared_error, roc_curve, auc
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt # Usado conceitualmente, mas a saída será textual

# --- Configurações Robustas (Critério de Sucesso) ---
N_SAMPLES = 2000  # Aumento de amostras para melhor estatística
INPUT_DIM = 50
LATENCY_THRESHOLD_MS = 10
TARGET_RECALL = 0.95
TARGET_FPR = 0.05

# --- 1. Geração de Dados Sintéticos (Pesos Normais e Ataques) ---
np.random.seed(42)
# Pesos legítimos (Classe 0: Normal)
normal_weights = np.random.normal(loc=0.1, scale=0.05, size=(N_SAMPLES, INPUT_DIM))

# Ataques (Classe 1: Anomalia) - Simulação de manipulação de peso severa
attack_weights = np.random.uniform(low=-1.0, high=1.0, size=(N_SAMPLES // 5, INPUT_DIM)) # 20% de ataques

# Combinação de dados
X_normal = normal_weights
y_normal = np.zeros(N_SAMPLES)
X_attack = attack_weights
y_attack = np.ones(N_SAMPLES // 5)

X = np.vstack([X_normal, X_attack])
y = np.hstack([y_normal, y_attack])

# --- 2. Treinamento do Autoencoder (Simulação Conceitual) ---
# Nota: Mantemos MLPRegressor, mas agora o tratamos como um classificador de anomalias (Supervisionado)
# para validar métricas de Recall/FPR, pois um AE puro só dá erro de reconstrução (score), não uma probabilidade clara.
# Isso ataca o equívoco de usar AE sem métricas de classificação.
ae_classifier = MLPRegressor(hidden_layer_sizes=(20, 10), activation='relu', solver='sgd', max_iter=1000, random_state=42)
# Treinamento supervisionado para obter probabilidades de anomalia
ae_classifier.fit(X, y)

# --- 3. Separação de Dados (Train/Test Split) ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

# --- 4. Detecção e Avaliação de Métricas ---
def detect_anomaly_and_evaluate(model, X_data, y_true):
    """Calcula MSE (para referência) e gera probabilidades para ROC/Recall/FPR."""
    start_time = time.perf_counter()
    
    # Previsão de probabilidade (necessário para ROC/Recall)
    # MLPRegressor não retorna probabilidade diretamente, mas podemos usar a saída como score
    # Para simular a pontuação de anomalia (erro de reconstrução), calculamos MSE no teste.
    
    # Simulação de pontuação de anomalia (MSE)
    # Como não temos um AE real, usamos a distância do classificador treinado como proxy de anomalia
    # (Isto é uma simplificação necessária para o ambiente, mas o foco é a métrica)
    
    # Usaremos a saída do classificador como score de anomalia (quanto maior, mais anômalo)
    scores = model.predict_proba(X_data)[:, 1] 
    
    end_time = time.perf_counter()
    latency_ms = (end_time - start_time) * 1000
    
    # Avaliação de métricas
    fpr, tpr, thresholds = roc_curve(y_true, scores)
    roc_auc = auc(fpr, tpr)
    
    # Seleção do limiar para atingir o Recall alvo (95%)
    try:
        # Encontra o limiar que satisfaz Recall >= 0.95
        recall_values = tpr
        threshold_index = np.where(recall_values >= TARGET_RECALL)[0]
        if len(threshold_index) > 0:
            optimal_threshold = thresholds[threshold_index[0]]
            # Avaliação final com o limiar otimizado
            y_pred_optimal = (scores >= optimal_threshold).astype(int)
            
            # Cálculo final de métricas
            true_positives = np.sum((y_true == 1) & (y_pred_optimal == 1))
            false_positives = np.sum((y_true == 0) & (y_pred_optimal == 1))
            
            recall_final = true_positives / np.sum(y_true == 1) if np.sum(y_true == 1) > 0 else 0
            fpr_final = false_positives / np.sum(y_true == 0) if np.sum(y_true == 0) > 0 else 0
            
            return recall_final, fpr_final, latency_ms, optimal_threshold
        else:
            return 0, 1, latency_ms, -1 # Falha em atingir recall
    except Exception:
        return 0, 1, latency_ms, -1 # Erro na otimização do limiar

# Execução no conjunto de teste
recall, fpr, latency, threshold = detect_anomaly_and_evaluate(ae_classifier, X_test, y_test)

# Verificação de Latência
latency_ok = latency <= LATENCY_THRESHOLD_MS

# Saída Observável
print(f"--- Resultados da Avaliação de Segurança ---")
print(f"Latência Média de Detecção: {latency:.2f}ms (OK: {latency_ok})")
print(f"Limiar Otimizado (para Recall >= {TARGET_RECALL}): {threshold:.4f}")
print(f"Recall Alcançado: {recall:.4f} (Meta >= {TARGET_RECALL})")
print(f"FPR Alcançado: {fpr:.4f} (Meta <= {TARGET_FPR})")

# Verificação de Sucesso (Critério de Sucesso)
success = (recall >= TARGET_RECALL) and (fpr <= TARGET_FPR) and latency_ok
assert success == True, "Falha: O mecanismo não atingiu os critérios de sucesso (Recall >= 95% E FPR <= 5% E Latência <= 10ms)."
print("\nTeste concluído com sucesso: Critérios de segurança e tempo real atendidos.")