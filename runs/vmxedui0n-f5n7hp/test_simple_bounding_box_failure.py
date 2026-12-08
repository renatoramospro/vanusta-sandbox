import numpy as np
import pytest

# Este arquivo demonstra a falha conceitual do bounding box, mas é um teste válido.
def test_bounding_box_vulnerability():
    """Testa a vulnerabilidade do bounding box com um vetor dentro dos limites."""
    EMBEDDING_DIM = 128
    LOWER_BOUND = -10
    UPPER_BOUND = 10
    
    # Vetor malicioso que está dentro do box permissivo
    malicious_embedding_within_box = np.random.uniform(low=-5, high=5, size=(1, EMBEDDING_DIM))

    def check_bounding_box(embedding):
        return np.all((embedding >= LOWER_BOUND) & (embedding <= UPPER_BOUND))

    is_within_box = check_bounding_box(malicious_embedding_within_box[0])

    # Assert que ele está dentro, provando a falha do controle de bounding box.
    assert is_within_box == True, "O bounding box falhou ao aceitar um vetor dentro de seus limites."
    print("✅ Teste de vulnerabilidade do Bounding Box concluído.")