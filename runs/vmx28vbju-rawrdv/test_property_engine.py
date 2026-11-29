import random
import copy
import pytest
from itertools import combinations

# --- Componentes do Motor ---

def generate_input(seed: int, max_size: int) -> list[int]:
    """Gerador declarativo determinístico baseado em semente."""
    random.seed(seed)
    return [random.randint(1, 100) for _ in range(max_size)]

def sort_function(data: list[int]) -> list[int]:
    """Função de ordenação a ser testada."""
    return sorted(data)

def check_idempotence(data: list[int]) -> bool:
    """Invariante: S(S(A)) == S(A) - Sempre Verdadeira."""
    s1 = sort_function(data)
    s2 = sort_function(s1)
    return s1 == s2

# Propriedade artificialmente falsa para N>1 e verdadeira para N<=1, para testar shrinking
def check_artificial_failure(data: list[int]) -> bool:
    """Retorna False se len(data) > 1, forçando a falha para N>1."""
    return len(data) <= 1

def find_minimal_counterexample(initial_example: list[int], property_checker: callable, max_attempts: int = 100) -> tuple[bool, list[int]]:
    """
    Encontra o contraexemplo mínimo usando shrinking guloso (iterando sobre subconjuntos).
    Retorna (True, minimal_example) se encontrar, ou (False, initial_example) se não reduzir.
    """
    current_example = initial_example
    
    for attempt in range(max_attempts):
        # 1. Verifica se o estado atual é um contraexemplo
        if not property_checker(current_example):
            # É um contraexemplo. Agora tenta reduzir.
            
            # 2. Tenta encontrar o menor subconjunto que ainda é contraexemplo
            original_len = len(current_example)
            
            # Itera de tamanho original - 1 até 1
            for k in range(original_len - 1, 0, -1):
                # Gera todos os subconjuntos de tamanho k
                for sub_tuple in combinations(current_example, k):
                    sub_example = list(sub_tuple)
                    
                    # 3. Verifica se o subconjunto ainda é um contraexemplo
                    if not property_checker(sub_example):
                        # Encontrou o menor subconjunto que falha. Este é o mínimo.
                        return True, sub_example
            
            # Se chegou aqui, o mínimo é de tamanho 1 (ou 0, mas o loop acima cobre até 1)
            if original_len > 0 and not property_checker([current_example[0]]):
                 return True, [current_example[0]] # Caso de tamanho 1
            
            # Se não conseguiu reduzir abaixo do tamanho atual, paramos aqui (embora o loop de k deva pegar)
            break 
        else:
            # A propriedade já é satisfeita no estado atual. Não há contraexemplo.
            return False, current_example
            
    # Se atingiu max_attempts sem reduzir ou encontrar o mínimo
    return False, current_example

def run_property_test_with_shrinking(seed: int, max_initial_size: int, property_checker: callable, max_shrinking_attempts: int = 100) -> tuple[bool, list[int]]:
    """Executa o teste de propriedade com shrinking até o mínimo ou limite."""
    
    # 1. Geração inicial determinística
    initial_example = generate_input(seed, max_initial_size)
    
    # 2. Execução do motor de shrinking
    success, result = find_minimal_counterexample(initial_example, property_checker, max_shrinking_attempts)
    
    return success, result

# --- Testes Pytest ---

SEED = 42
MAX_SIZE = 5
MAX_ATTEMPTS = 100

def test_determinism_and_shrinking():
    """
    Testa se a mesma semente gera o mesmo contraexemplo mínimo (tamanho 1)
    e se o shrinking é concluído em <= 100 tentativas, usando a propriedade artificial.
    """
    # Execução 1
    success1, result1 = run_property_test_with_shrinking(SEED, MAX_SIZE, check_artificial_failure, MAX_ATTEMPTS)
    
    # Execução 2 (Verifica determinismo)
    success2, result2 = run_property_test_with_shrinking(SEED, MAX_SIZE, check_artificial_failure, MAX_ATTEMPTS)
    
    # Critério de Sucesso:
    # 1. Determinismo (100%): As execuções devem ser idênticas.
    assert success1 == success2, "FALHA DE DETERMINISMO: Execuções com a mesma semente divergiram."
    assert result1 == result2, "FALHA DE DETERMINISMO: Os contraexemplos gerados divergiram."
    
    # 2. Redução Mínima e Sucesso: O motor deve concluir com sucesso (True) e o resultado deve ser o caso base (tamanho 1).
    assert success1 is True, "FALHA DE SHRINKING: O motor não conseguiu concluir a busca do caso base dentro do limite de tentativas."
    assert len(result1) == 1, "FALHA DE SHRINKING: O contraexemplo não foi reduzido ao tamanho mínimo (1)."

def test_idempotence_property():
    """Testa uma propriedade real (idempotência de ordenação) que deve sempre ser verdadeira."""
    # Como a propriedade é sempre verdadeira, o motor deve retornar sucesso=False (não encontrou contraexemplo)
    success, result = run_property_test_with_shrinking(SEED, MAX_SIZE, check_idempotence, MAX_ATTEMPTS)
    
    # Esperamos que NÃO encontre contraexemplo (success=False)
    assert success is False, "FALHA DE IDEMPOTÊNCIA: Motor reportou contraexemplo para propriedade sempre verdadeira."
    # O resultado deve ser o exemplo inicial, pois não houve falha
    assert len(result) == MAX_SIZE, "FALHA DE IDEMPOTÊNCIA: O resultado deve ser o exemplo inicial quando a propriedade é sempre verdadeira."

def test_edge_case_size_one():
    """Testa caso de borda: tamanho inicial 1 (deve ser sucesso=False)."""
    # Força a geração de um exemplo de tamanho 1
    def check_size_one(data: list[int]) -> bool:
        return len(data) == 1
    
    # Simula a geração de um exemplo de tamanho 1 (ignorando o gerador aleatório para este teste de borda)
    initial_example_size_one = [10]
    success, result = find_minimal_counterexample(initial_example_size_one, check_size_one, MAX_ATTEMPTS)
    
    # Se a propriedade é len(data)==1, e o input é len=1, a propriedade é satisfeita.
    assert success is False, "FALHA DE BORDA: Motor reportou contraexemplo para entrada de tamanho 1."
    assert len(result) == 1, "FALHA DE BORDA: O resultado deve ser o input de tamanho 1."