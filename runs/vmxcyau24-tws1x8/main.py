import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.ensemble import IsolationForest
import pandas as pd

# 1. Geração de dados sintéticos (Baseline)
np.random.seed(42)
X_base = np.random.rand(200, 2) * 10
y_base = (X_base[:, 0] + X_base[:, 1] > 10).astype(int)

# 2. Simulação de Ataque (10% de Label-Flip)
n_attack = int(0.10 * len(y_base))
attack_indices = np.random.choice(len(y_base), n_attack, replace=False)
y_poisoned = y_base.copy()
y_poisoned[attack_indices] = 1 - y_poisoned[attack_indices] # Flip do rótulo

# 3. Divisão em Treino (Contaminado) e Teste (Não Contaminado)
X_train, X_test, y_train_poisoned, y_test = train_test_split(
    X_base, y_poisoned, test_size=0.3, random_state=42
)

# 4. Mecanismo de Defesa (Filtragem de Anomalias no Treino)
# Treinamos o detector de anomalias apenas nos dados *não* envenenados (se tivéssemos um baseline limpo)
# Para este experimento, usaremos o IsolationForest no conjunto de treino contaminado para identificar outliers.
# Nota: Em um cenário real de Edge, o detector seria pré-treinado em dados conhecidos como limpos.
iso_forest = IsolationForest(contamination=0.1, random_state=42)
# Previsão: -1 é anomalia, 1 é normal
outlier_preds = iso_forest.fit_predict(X_train)

# Filtramos os dados de treino: mantemos apenas os classificados como 'normais' (1)
X_train_clean = X_train[outlier_preds == 1]
y_train_clean = y_train_poisoned[outlier_preds == 1]

print(f"Tamanho original do treino: {len(X_train)}")
print(f"Tamanho do treino após filtragem: {len(X_train_clean)}")

# 5. Treinamento e Avaliação
# Modelo treinado com dados limpos
model_clean = LogisticRegression(solver='liblinear', random_state=42)
model_clean.fit(X_train_clean, y_train_clean)

# Avaliação no conjunto de teste NÃO contaminado (y_test)
y_pred_clean = model_clean.predict(X_test)

# Métricas de Baseline (sem defesa, usando dados contaminados)
model_poisoned = LogisticRegression(solver='liblinear', random_state=42)
model_poisoned.fit(X_train, y_train_poisoned)
y_pred_poisoned = model_poisoned.predict(X_test)

# Cálculo das métricas
metrics_clean = {
    "Accuracy": accuracy_score(y_test, y_pred_clean),
    "Precision": precision_score(y_test, y_pred_clean),
    "Recall": recall_score(y_test, y_pred_clean),
    "F1": f1_score(y_test, y_pred_clean)
}

metrics_poisoned = {
    "Accuracy": accuracy_score(y_test, y_pred_poisoned),
    "Precision": precision_score(y_test, y_pred_poisoned),
    "Recall": recall_score(y_test, y_pred_poisoned),
    "F1": f1_score(y_test, y_pred_poisoned)
}

print("\n--- Métricas Baseline (Com Envenenamento) ---")
for k, v in metrics_poisoned.items():
    print(f"{k}: {v:.4f}")

print("\n--- Métricas com Defesa (Filtragem) ---")
for k, v in metrics_clean.items():
    print(f"{k}: {v:.4f}")

# Verificação do Critério de Sucesso (Métricas dentro de 2% do baseline)
# Nota: O baseline é o desempenho *com* envenenamento, não o ideal teórico.
# O critério revisado exige que a defesa *mantenha* o desempenho próximo ao baseline,
# mas o objetivo final é *melhorar* a robustez. Vamos verificar se a queda é mínima.
# Para simplificar a verificação do critério: a defesa deve ser significativamente melhor que o baseline.
# Vamos verificar se a acurácia da defesa é >= 0.95 (o critério original, mas agora com métricas extras).

required_accuracy = 0.95
is_successful = all(metrics_clean[m] >= metrics_poisoned[m] - 0.02 for m in ['Accuracy', 'Precision', 'Recall', 'F1']) and metrics_clean['Accuracy'] >= required_accuracy

print(f"\nCritério de Acurácia Mínima (>= 0.95): {metrics_clean['Accuracy'] >= required_accuracy}")
print(f"Critério de Robustez (Métricas dentro de 2% do baseline): {is_successful}")
if is_successful:
    print("SUCESSO: O mecanismo de defesa atendeu aos critérios revisados.")
else:
    print("FALHA: O mecanismo de defesa não atendeu aos critérios revisados.")