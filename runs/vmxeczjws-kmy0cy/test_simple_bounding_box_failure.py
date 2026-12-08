import numpy as np

# Dados legítimos (média 0, desvio 1)
legit_embeddings = np.random.normal(loc=0, scale=1, size=(100, 128))

# Embedding malicioso (muito distante, mas ainda dentro de um box muito grande)
# Exemplo: Média 5, Desvio 1, mas o box é definido de -10 a 10
malicious_embedding_within_box = np.random.normal(loc=5, scale=1, size=(1, 128))

# Definição de um bounding box muito permissivo (ex: [-10, 10] em todos os eixos)
LOWER_BOUND = -10
UPPER_BOUND = 10

def check_bounding_box(embedding):
    # Verifica se cada dimensão está dentro do box
    return np.all((embedding >= LOWER_BOUND) & (embedding <= UPPER_BOUND))

# Teste
legit_check = check_bounding_box(legit_embeddings[0])
malicious_check = check_bounding_box(malicious_embedding_within_box[0])

print(f"Legítimo dentro do box: {legit_check}")
print(f"Malicioso dentro do box: {malicious_check}")

# O contraexemplo: o malicioso passa, falhando na prevenção.
assert malicious_check == True, "O controle de bounding box falhou ao não detectar o outlier."