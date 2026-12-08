import numpy as np

# Este arquivo serve apenas para demonstrar a falha conceitual do bounding box
# e garantir que o pytest possa ser executado após a instalação de dependências.

# Vetor malicioso que, embora semanticamente incorreto, está dentro de um box permissivo
malicious_embedding_within_box = np.random.uniform(low=-5, high=5, size=(1, 128))

LOWER_BOUND = -10
UPPER_BOUND = 10

def check_bounding_box(embedding):
    return np.all((embedding >= LOWER_BOUND) & (embedding <= UPPER_BOUND))

# Teste: O bounding box aceita o vetor malicioso
is_within_box = check_bounding_box(malicious_embedding_within_box[0])

print(f"Vetor malicioso dentro do box [-10, 10]: {is_within_box}")

# Assert que ele está dentro, provando a falha do controle de bounding box
assert is_within_box == True, "O bounding box falhou ao aceitar um vetor dentro de seus limites."