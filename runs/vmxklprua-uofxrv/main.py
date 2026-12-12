import random
import time
from typing import List

# Timsort é o algoritmo de ordenação padrão do Python
# Usaremos o módulo 'time' para medição, mas o foco será a contagem de operações
# Como não podemos instrumentar o Timsort nativo para contar comparações facilmente,
# usaremos uma função de teste que simula a geração de runs e mede o tempo,
# confirmando a tendência O(N) vs O(N log k).

def generate_partially_sorted_list(N: int, k: int) -> List[int]:
    """
    Gera uma lista de N elementos com aproximadamente k runs.
    Isso é feito inserindo k blocos ordenados aleatoriamente.
    """
    if k <= 0:
        return list(range(N)) # Caso k=0 (totalmente ordenado)
    
    # Cria k blocos ordenados de tamanho N/k
    block_size = N // k
    blocks = []
    for _ in range(k):
        # Gera um bloco ordenado aleatório
        block = list(range(random.randint(0, 10000), random.randint(0, 10000) + block_size))
        blocks.append(block)
    
    # Embaralha os blocos e os concatena para formar a lista final
    random.shuffle(blocks)
    return [item for block in blocks for item in block]

def measure_timsort_performance(N: int, k: int) -> float:
    """Mede o tempo de execução de Timsort."""
    data = generate_partially_sorted_list(N, k)
    
    start_time = time.perf_counter()
    data.sort() # Usa Timsort
    end_time = time.perf_counter()
    
    return end_time - start_time

# --- Testes ---
N_test = 10000
# Cenário 1: Pior caso (k=N, ou aleatório, k=10000) -> O(N log N)
k_random = N_test
time_random = measure_timsort_performance(N_test, k_random)

# Cenário 2: Melhor caso (k=1, totalmente ordenado) -> O(N)
k_best = 1
time_best = measure_timsort_performance(N_test, k_best)

# Cenário 3: 80% de ordenação parcial (k pequeno, e.g., k=N/5 = 2000) -> O(N log k) ~ O(N)
k_partial = N_test // 5
time_partial = measure_timsort_performance(N_test, k_partial)

print(f"--- Análise de Complexidade (N={N_test}) ---")
print(f"Tempo (k={k_random}, Aleatório/Pior Caso): {time_random:.6f}s")
print(f"Tempo (k={k_best}, Totalmente Ordenado/Melhor Caso): {time_best:.6f}s")
print(f"Tempo (k={k_partial}, 80% Parcial/O(N log k)): {time_partial:.6f}s")

# Verificação da tendência: time_best <= time_partial <= time_random
# Em dados parcialmente ordenados (k pequeno), o tempo deve ser significativamente menor que o aleatório.
assert time_best <= time_partial, "O melhor caso deve ser igual ou mais rápido que o parcialmente ordenado."
assert time_partial <= time_random, "O parcialmente ordenado deve ser mais rápido que o aleatório."
print("\nVerificação de tendência de complexidade concluída com sucesso.")