import random
import copy
import pytest

# --- Componentes do Motor ---

def generate_input(seed: int, max_size: int) -> list[int]:
    """Gerador declarativo determinístico baseado em semente."""
    random.seed(seed)
    # Gera uma lista de inteiros aleatórios
    return [random.randint(1, 100) for _ in range(max_size)]

def sort_function(data: list[int]) -> list[int]:
    """Função de ordenação a ser testada."""
    return sorted(data)

def check_idempotence(data: list[int]) -> bool:
    """Invariante: S(S(A)) == S(A)"""
    s1 = sort_function(data)
    s2 = sort_function(s1)
    return s1 == s2

# Propriedade artificialmente falsa para N>1 e verdadeira para N<=1, para testar shrinking
def check_artificial_failure(data: list[int]) -> bool:
    """Retorna False se len(data) > 1, forçando a falha para N>1."""
    return len(data) <= 1

def shrink_example(example: list[int]) -> list[int]:
    """Estratégia de shrinking: remove um elemento aleatoriamente."""
    if not example:
        return []
    # Cria uma cópia e remove um elemento aleatório
    new_example = copy.deepcopy(example)
    # Nota: O random.randrange aqui depende da semente inicial, garantindo determinismo no shrink
    idx_to_remove = random.randrange(len(new_example))
    new_example.pop(idx_to_remove)
    return new_example

def run_property_test_with_shrinking(seed: int, max_initial_size: int, max_shrinking_attempts: int = 100) -> tuple[bool, list[int]]:
    """Executa o teste de propriedade com shrinking até o mínimo ou limite."""
    
    # 1. Geração inicial determinística
    initial_example = generate_input(seed, max_initial_size)
    current_example = initial_example
    
    for attempt in range(max_shrinking_attempts):
        # Verifica se a propriedade falha no estado atual
        if not check_artificial_failure(current_example):
            # Propriedade satisfeita (ou caso base N<=1), retorna sucesso e o exemplo
            return True, current_example
        
        # Se falhou, tenta encolher
        current_example = shrink_example(current_example)
        
    # Se o loop terminar sem satisfazer a propriedade dentro do limite de tentativas
    return False, current_example

# Testes compatíveis com pytest
def test_idempotence_property():
    """Testa uma propriedade real (Idempotência de Ordenação) que deve ser sempre verdadeira."""
    SEED_IDEMPOTENCE = 101
    initial_example = generate_input(SEED_IDEMPOTENCE, 5)
    
    # Verifica a propriedade real
    assert check_idempotence(initial_example) is True, "FALHA CONCEITUAL: Idempotência de ordenação falhou."

def test_determinism_and_shrinking():
    """
    Testa se a mesma semente gera o mesmo contraexemplo mínimo (tamanho 1)
    e se o shrinking é concluído em <= 100 tentativas.
    """
    SEED = 42
    MAX_SIZE = 5
    MAX_ATTEMPTS = 100
    
    # Execução 1
    success1, result1 = run_property_test_with_shrinking(SEED, MAX_SIZE, MAX_ATTEMPTS)
    
    # Execução 2 (Verifica determinismo)
    success2, result2 = run_property_test_with_shrinking(SEED, MAX_SIZE, MAX_ATTEMPTS)
    
    # Critério de Sucesso:
    # 1. Determinismo (100%): As execuções devem ser idênticas.
    assert success1 == success2, "FALHA DE DETERMINISMO: Execuções com a mesma semente divergiram."
    assert result1 == result2, "FALHA DE DETERMINISMO: Os contraexemplos gerados divergiram."
    
    # 2. Redução Mínima e Sucesso: O motor deve concluir com sucesso (True) e o resultado deve ser o caso base (tamanho 1).
    assert success1 is True, "FALHA DE SHRINKING: O motor não conseguiu concluir a busca do caso base dentro do limite de tentativas."
    assert len(result1) == 1, "FALHA DE SHRINKING: O contraexemplo não foi reduzido ao tamanho mínimo (1)."
