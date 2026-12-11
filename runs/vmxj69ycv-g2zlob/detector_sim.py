import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, confusion_matrix

# Simulação de dados: 0 = Normal, 1 = Ataque
# Características: Média de potência, Desvio Padrão de potência, Assimetria espectral (proxy)
# Cenário 1: Normal (Baixo ruído)
X_normal = np.random.normal(loc=1.0, scale=0.05, size=(100, 3))
y_normal = np.zeros(100)

# Cenário 2: Jamming de Amplitude (Alto desvio padrão)
X_jamming = np.random.normal(loc=1.0, scale=0.3, size=(100, 3))
y_jamming = np.ones(100)

# Cenário 3: Laser Injection (Assimetria alta, potência média ligeiramente alterada)
X_laser = np.random.normal(loc=1.1, scale=0.1, size=(100, 3))
X_laser[:, 2] = np.random.uniform(0.5, 1.5, 100) # Alta assimetria
y_laser = np.ones(100)

# Combinação dos dados
X = np.vstack([X_normal, X_jamming, X_laser])
y = np.hstack([y_normal, y_jamming, y_laser])

# Treinamento do Classificador (Simulando o pipeline de ML)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
model = LogisticRegression()
model.fit(X_train, y_train)

# Avaliação
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]

# Métricas de Sucesso (TPR/FPR e AUC-ROC)
tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
TPR = tp / (tp + fn) if (tp + fn) > 0 else 0  # Taxa de Detecção
FPR = fp / (fp + tn) if (fp + tn) > 0 else 0  # Taxa de Falso Alarme
AUC = roc_auc_score(y_test, y_proba)

print(f"--- Resultados da Simulação de Detecção ---")
print(f"Taxa de Detecção (TPR): {TPR:.4f}")
print(f"Taxa de Falso Alarme (FPR): {FPR:.4f}")
print(f"AUC-ROC: {AUC:.4f}")

# Verificação do critério de sucesso (AUC >= 0.95)
if AUC >= 0.95 and TPR >= 0.95:
    print("\nSUCESSO CONCEITUAL: O modelo atende aos requisitos mínimos de precisão (AUC >= 0.95 e TPR >= 0.95).")
else:
    print("\nFALHA CONCEITUAL: O modelo não atende aos requisitos mínimos de precisão.")