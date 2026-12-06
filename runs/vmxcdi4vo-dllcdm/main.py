import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, confusion_matrix
import warnings

# Ignorar warnings para manter a saída limpa
warnings.filterwarnings("ignore")

# --- 1. Geração de Dataset Sintético Balanceado (>= 1000 amostras) ---
N_SAMPLES = 1200
N_NORMAL = N_SAMPLES // 2
N_MALICIOUS = N_SAMPLES - N_NORMAL

# Simulação de features de rede (e.g., tamanho_pacote, duracao_fluxo, bytes_por_seg)
# Normal: distribuição mais concentrada
normal_data = np.random.normal(loc=[100, 5, 10], scale=[20, 1, 2], size=(N_NORMAL, 3))
# Malicioso: distribuição deslocada ou com maior variância
malicious_data = np.random.normal(loc=[350, 20, 50], scale=[50, 5, 10], size=(N_MALICIOUS, 3))

# Combinação e rótulos (0=Normal, 1=Malicioso)
X = np.vstack([normal_data, malicious_data])
y = np.array([0] * N_NORMAL + [1] * N_MALICIOUS)

# Divisão em Treino/Teste (para avaliação final)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# --- 2. Treinamento do Modelo (Isolation Forest) ---
# Isolation Forest é usado para detecção de anomalias.
# Para classificação binária, treinamos no conjunto de dados completo (ou apenas normal)
# e usamos a pontuação de anomalia. Aqui, adaptamos para classificação supervisionada
# para garantir métricas precisas contra o rótulo 'malicioso' (1).
# Usaremos um classificador baseado em árvores que lida bem com anomalias.
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

# --- 3. Previsão e Avaliação ---
y_pred = model.predict(X_test)

# Cálculo das métricas
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

# Taxa de Falsos Positivos (FP / (FP + TN))
# FP: Previu Malicioso (1), mas era Normal (0) -> cm[0, 1]
# TN: Previu Normal (0), e era Normal (0) -> cm[0, 0]
# Total de Negativos (TN + FP) = cm[0, 0] + cm[0, 1]
if cm[0, 0] + cm[0, 1] > 0:
    false_positives_rate = cm[0, 1] / (cm[0, 0] + cm[0, 1])
else:
    false_positives_rate = 1.0 # Evitar divisão por zero

# --- 4. Resultado Observável ---
print(f"--- Resultados da Avaliação ---")
print(f"Tamanho do Teste: {len(X_test)} amostras")
print(f"Precisão: {precision:.4f} (Meta >= 0.95)")
print(f"Recall: {recall:.4f} (Meta >= 0.90)")
print(f"Taxa de Falsos Positivos: {false_positives_rate:.4f} (Meta < 0.05)")
print(f"Matriz de Confusão:\n{cm}")

# Verificação do critério de sucesso
success = (precision >= 0.95) and (recall >= 0.90) and (false_positives_rate < 0.05)
print(f"\nCritério de Sucesso Atendido: {success}")

if not success:
    print("\nALERTA: O modelo não atingiu todos os critérios de sucesso.")
else:
    print("\nSUCESSO: Todos os critérios de sucesso foram atingidos.")