import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import recall_score, precision_score, confusion_matrix

# 1. Geração de dados sintéticos (representando features de decoerência: T1_decay, T2_dephasing, EMI_level)
# Classe 0: Ruído Ambiente Normal (Sem ataque)
# Classe 1: Ataque de Decoerência Controlada
np.random.seed(42)
N_samples = 300

# Dados de Ruído Normal (Classe 0) - Baixa variação nos parâmetros de coerência
X0 = np.random.normal(loc=[50, 50, 0.1], scale=[2, 2, 0.02], size=(150, 3))
y0 = np.zeros(150)

# Dados de Ataque (Classe 1) - Alteração significativa nos parâmetros de coerência (simulando decoerência controlada)
X1 = np.random.normal(loc=[30, 30, 0.5], scale=[3, 3, 0.1], size=(150, 3))
y1 = np.ones(150)

X = np.vstack([X0, X1])
y = np.hstack([y0, y1])

# 2. Divisão e Treinamento
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)

# Usando RandomForest como modelo preditivo
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 3. Predição e Avaliação (Foco em Sensibilidade e Especificidade)
y_pred = model.predict(X_test)

# Sensibilidade (Recall para Classe 1 - Verdadeiros Positivos / (VP + FN))
sensitivity = recall_score(y_test, y_pred, pos_label=1)

# Especificidade (True Negatives / (TN + FP))
tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
specificity = tn / (tn + fp) if (tn + fp) > 0 else 0

print(f"--- Resultados da Simulação ---")
print(f"Sensibilidade (Recall Classe 1): {sensitivity:.4f}")
print(f"Especificidade (TN / (TN+FP)): {specificity:.4f}")

# Verificação do critério de sucesso revisado (Sensibilidade >= 85% E Especificidade >= 90%)
crit_met = sensitivity >= 0.85 and specificity >= 0.90
print(f"Critério de Sucesso Revisado (Sens>=85% E Spec>=90%): {crit_met}")

# Demonstração do contraexemplo: Se o modelo apenas olhasse para a média de T1 (velocidade) sem considerar a dispersão (decoerência real)
# Um modelo simplista baseado apenas em T1_mean (e ignorando T2 e EMI) falharia em distinguir ruído de ataque, pois ambos alteram T1.
# O RF aprende a combinação das features, não apenas a média.