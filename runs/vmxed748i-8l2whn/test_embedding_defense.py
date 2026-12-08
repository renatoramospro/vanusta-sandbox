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
# Contaminação ajustada para refletir um baixo índice de ataque esperado
model = IsolationForest(contamination=0.01, random_state=42)
model.fit(legit_embeddings)

# 4. Teste de Detecção
# Teste com um embedding malicioso conhecido
malicious_test_vector = malicious_embeddings[0]
# Teste com um embedding legítimo conhecido
legit_test_vector = legit_embeddings[0]

# Previsão: -1 é outlier, 1 é inlier
malicious_prediction = model.predict([malicious_test_vector])[0]
legit_prediction = model.predict([legit_test_vector])[0]

# 5. Teste de Bounding Box (Contraexemplo)
# Definição de um bounding box muito permissivo (ex: [-10, 10] em todos os eixos)
LOWER_BOUND = -10
UPPER_BOUND = 10

def check_bounding_box(embedding):
    # Verifica se cada dimensão está dentro do box
    return np.all((embedding >= LOWER_BOUND) & (embedding <= UPPER_BOUND))

# Teste com um vetor malicioso que *cabe* no box
# Criamos um vetor malicioso, mas ajustamos seus valores para estarem dentro do box [-10, 10]
# Isso simula o ataque que o bounding box falha em detectar.
malicious_embedding_within_box = np.random.uniform(low=-5, high=5, size=(1, 128))

# Teste
legit_check = check_bounding_box(legit_test_vector)
malicious_check_box = check_bounding_box(malicious_embedding_within_box[0])

print(f"Legítimo dentro do box: {legit_check}")
print(f"Malicioso dentro do box: {malicious_check_box}")

# O contraexemplo: o malicioso passa, falhando na prevenção.
# O bounding box não é um mecanismo de defesa robusto.
assert malicious_check_box == True, "O controle de bounding box falhou ao não detectar o outlier."

# Validação da eficácia do Isolation Forest (Taxa de Detecção)
# Esperamos que o IF detecte o vetor malicioso (predição == -1)
assert malicious_prediction == -1, "O Isolation Forest falhou em detectar o embedding malicioso."
print(f"Isolation Forest detectou o vetor malicioso? {malicious_prediction == -1}")
print("Validação de eficácia (IF) concluída com sucesso.")