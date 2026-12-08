import numpy as np
from sklearn.ensemble import IsolationForest
import random

# 1. Simulação de dados legítimos (Distribuição normal)
np.random.seed(42)
legit_embeddings = np.random.normal(loc=0, scale=1, size=(100, 128))

# 2. Simulação de embeddings maliciosos (Outliers extremos)
# Estes vetores são intencionalmente distantes da distribuição legítima
malicious_embeddings = np.random.uniform(low=10, high=15, size=(10, 128))

# 3. Treinamento do detector (Isolation Forest)
# O modelo é treinado apenas nos dados legítimos
model = IsolationForest(contamination=0.01, random_state=42)
model.fit(legit_embeddings)

# 4. Teste de Detecção
# Prever os dados legítimos (deve ser 1) e os maliciosos (deve ser -1)
legit_predictions = model.predict(legit_embeddings)
malicious_predictions = model.predict(malicious_embeddings)

# 5. Avaliação da Taxa de Detecção
# Esperamos que todos os 10 maliciosos sejam classificados como anomalias (-1)
detected_malicious = np.sum(malicious_predictions == -1)
total_malicious = len(malicious_embeddings)
detection_rate = detected_malicious / total_malicious

print(f"Total de embeddings maliciosos injetados: {total_malicious}")
print(f"Embeddings maliciosos detectados: {detected_malicious}")
print(f"Taxa de detecção de injeção: {detection_rate:.2f}")

# Verificação do critério de sucesso (Taxa >= 90%)
assert detection_rate >= 0.90, "Falha no critério de sucesso: Taxa de detecção abaixo de 90%."