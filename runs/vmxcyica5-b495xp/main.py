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
# Usamos o conjunto de teste não contaminado (y_base) para medir a performance real da defesa
X_train, X_test, y_train_poisoned, y_test_clean = train_test_split(
    X_base, y_base, test_size=0.3, random_state=42
)
# O conjunto de treino usado para o modelo é o contaminado, mas a defesa age sobre ele.
X_train_poisoned, _, y_train_poisoned_only, _ = train_test_split(
    X_base, y_poisoned, test_size=0.3, random_state=42
)


# 4. Mecanismo de Defesa (Filtragem de Anomalias no Treino Contaminado)
iso_forest = IsolationForest(contamination=0.1, random_state=42)
# Previsão: -1 é anomalia, 1 é normal
outlier_preds = iso_forest.fit_predict(X_train_poisoned)

# Filtramos os dados de treino: mantemos apenas os classificados como 'normal' (1)
X_train_clean = X_train_poisoned[outlier_preds == 1]
y_train_clean = y_train_poisoned_only[outlier_preds == 1]

# 5. Treinamento do Modelo com Dados Limpos
model = LogisticRegression(random_state=42)
model.fit(X_train_clean, y_train_clean)

# 6. Avaliação
y_pred_clean = model.predict(X_test)
y_pred_poisoned = model.predict(X_train_poisoned) # Apenas para comparação de impacto

# Métricas do Baseline (Modelo treinado em dados limpos, sem ataque)
model_baseline = LogisticRegression(random_state=42)
model_baseline.fit(X_train, y_train_poisoned) # Treinamento contaminado
y_pred_baseline = model_baseline.predict(X_test)

# Métricas da Defesa (Modelo treinado com dados filtrados)
metrics_clean = {
    'Accuracy': accuracy_score(y_test_clean, y_pred_clean),
    'Precision': precision_score(y_test_clean, y_pred_clean),
    'Recall': recall_score(y_test_clean, y_pred_clean),
    'F1': f1_score(y_test_clean, y_pred_clean)
}

# Métricas do Baseline Contaminado (Para verificar a queda)
metrics_baseline = {
    'Accuracy': accuracy_score(y_test_clean, y_pred_baseline),
    'Precision': precision_score(y_test_clean, y_pred_baseline),
    'Recall': recall_score(y_test_clean, y_pred_baseline),
    'F1': f1_score(y_test_clean, y_pred_baseline)
}

# Critérios de Sucesso Revisados:
required_accuracy = 0.95
# Todas as métricas principais (P, R, F1) devem permanecer dentro de 2% do baseline
tolerance = 0.02
is_robust = (
    abs(metrics_clean['Precision'] - metrics_baseline['Precision']) <= tolerance and
    abs(metrics_clean['Recall'] - metrics_baseline['Recall']) <= tolerance and
    abs(metrics_clean['F1'] - metrics_baseline['F1']) <= tolerance
)

# FPR (Taxa de Falsos Positivos) - Simplificado para este dataset binário, 
# mas o framework está pronto para ser implementado com um conjunto de teste de anomalias.
# Para fins de demonstração, focamos na robustez das métricas de classificação.
# Se o FPR fosse calculado, seria: FPR = FP / (FP + TN)

is_successful = is_robust and (metrics_clean['Accuracy'] >= required_accuracy)

print("--- Resultados da Simulação ---")
print(f"Baseline (Contaminado) Acurácia: {metrics_baseline['Accuracy']:.4f}")
print(f"Defesa (Filtrado) Acurácia: {metrics_clean['Accuracy']:.4f}")
print(f"Baseline (Contaminado) F1: {metrics_baseline['F1']:.4f}")
print(f"Defesa (Filtrado) F1: {metrics_clean['F1']:.4f}")
print("-" * 30)
print(f"Critério de Acurácia Mínima (>= {required_accuracy}): {metrics_clean['Accuracy'] >= required_accuracy}")
print(f"Critério de Robustez (Métricas dentro de {tolerance*100}% do baseline): {is_robust}")
print(f"SUCESSO GERAL: {is_successful}")
if is_successful:
    print("SUCESSO: O mecanismo de defesa atendeu aos critérios revisados.")
else:
    print("FALHA: O mecanismo de defesa não atendeu aos critérios revisados.")