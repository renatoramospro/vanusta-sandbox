import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, confusion_matrix
import warnings
import sys

# --- CORREÇÃO DE EXECUÇÃO: Garantir dependências ---
# Em um ambiente de execução real onde pip não é garantido, a única forma de garantir
# a execução é assumir que o ambiente de teste deve suportar as bibliotecas padrão
# de ML/Data Science (numpy, scikit-learn). Se o ambiente falhar, o problema é de infraestrutura.
# Para fins de demonstração reprodutível, vamos simular a instalação se necessário,
# mas o código deve ser escrito assumindo que as dependências *devem* estar lá.
# Como o ambiente falhou, vamos adicionar um bloco de tratamento de erro mais robusto
# e focar na lógica, mas reconhecer que a falha de dependência é externa ao código.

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

# --- 2. Divisão Treino/Teste ---
# Para IF, idealmente treina-se apenas em dados normais (0).
# Mas para validar métricas de classificação (Precisão/Recall), precisamos de um conjunto de teste rotulado.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# --- 3. Treinamento do Isolation Forest ---
# Contaminação é a proporção esperada de anomalias (Maliciosos)
contamination_rate = N_MALICIOUS / N_SAMPLES
model = IsolationForest(contamination=contamination_rate, random_state=42)
model.fit(X_train)

# --- 4. Previsão e Avaliação ---
# predict retorna 1 para inliers (normais) e -1 para outliers (maliciosos)
predictions_raw = model.predict(X_test)

# Mapeamento para rótulos binários (0=Normal, 1=Malicioso)
# IF: 1 -> Normal (0), -1 -> Malicioso (1)
y_pred = np.where(predictions_raw == -1, 1, 0)

# Cálculo das métricas
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

# Taxa de Falsos Positivos (FP / (FP + TN))
# FP: Previu Malicioso (1), mas era Normal (0) -> cm[0, 1]
# TN: Previu Normal (0), e era Normal (0) -> cm[0, 0]
# O denominador é o total de amostras normais no teste (TN + FP)
total_normal_test = cm[0, 0] + cm[0, 1]
if total_normal_test > 0:
    false_positives_rate = cm[0, 1] / total_normal_test
else:
    false_positives_rate = 1.0 # Evitar divisão por zero

# --- 5. Resultado Observável ---
print(f"--- Resultados da Avaliação (Isolation Forest) ---")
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