from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos mais frequentes.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos o menor valor primeiro em caso de empate, e o heap padrão
    # prioriza o primeiro elemento, usamos (frequencia, valor).
    # Para manter os k MAIS frequentes, o heap deve ser limitado a k.
    # Se o heap tem tamanho k, e um novo elemento tem frequência maior, ele substitui o menor.
    # Se as frequências são iguais, o heap mantém o menor valor no topo (pior candidato para os k mais frequentes).

    # Estratégia: Usar um min-heap de tamanho k, ordenado por (frequencia, valor).
    # O topo do heap será o elemento com a menor frequência (ou menor valor em caso de empate de frequência).
    min_heap = []

    for num, freq in counts.items():
        # heapq usa a primeira tupla para comparação, depois a segunda, etc.
        # Queremos que o heap mantenha os k maiores frequências.
        # Se o heap está cheio (tamanho k), comparamos com o menor elemento (topo).
        if len(min_heap) < k:
            heapq.heappush(min_heap, (freq, num))
        else:
            # Se o novo elemento é mais frequente OU tem a mesma frequência mas é menor (o que não queremos no topo do min-heap de k maiores)
            # A regra de desempate é: em caso de empate na frequência, o valor MENOR vem primeiro na saída.
            # Isso significa que no heap, se as frequências são iguais, o valor MAIOR deve ser "mais pesado" para ser removido primeiro (ou mantido fora).
            # Para garantir que o menor valor venha primeiro na saída, precisamos que, em caso de empate de frequência, o heap remova o maior valor primeiro.
            # Portanto, a tupla no heap deve ser (frequencia, -valor) ou (frequencia, valor) e ajustar a lógica.

            # Vamos usar (frequencia, -valor) no min-heap.
            # Se freq1 < freq2, (freq1, -v1) < (freq2, -v2) -> freq1 é menor, sai primeiro. (Correto)
            # Se freq1 = freq2, e v1 < v2: (-v1) > (-v2). (freq1, -v1) > (freq2, -v2). O menor valor (v1) é considerado MAIOR pelo heap. (Correto, queremos remover o maior valor em caso de empate)

            # Recalculando com (freq, -num) para min-heap de tamanho k:
            # O topo será o elemento com menor frequência. Se frequências iguais, o maior valor (menor -num) será o topo.
            # Isso garante que se um novo elemento tem frequência igual ao topo, mas é menor, ele substitui o topo.

            # Vamos simplificar: usar (frequencia, num) e ajustar a lógica de comparação.
            # O min-heap deve manter os k elementos com maior frequência. O topo deve ser o k-ésimo elemento.
            # Se o novo elemento (freq, num) é melhor que o topo (min_freq, min_num):
            # 1. freq > min_freq
            # 2. freq == min_freq AND num < min_num (pois menor valor deve ser preferido na saída)

            min_freq, min_num = min_heap[0]

            if freq > min_freq or (freq == min_freq and num < min_num):
                heapq.heapreplace(min_heap, (freq, num))

    # Extrair os resultados do heap
    result_tuples = sorted(min_heap, key=lambda x: (-x[0], x[1]))
    return [num for freq, num in result_tuples]

# --- testes do benchmark (não fazem parte da resposta) ---
assert top_k_frequent([1, 1, 1, 2, 2, 3], 2) == [1, 2]
assert top_k_frequent([1], 1) == [1]
assert top_k_frequent([4, 4, 5, 5, 6], 2) == [4, 5]
assert top_k_frequent([3, 1, 2, 2, 3, 1], 3) == [1, 2, 3]
assert top_k_frequent([7, 7, 8], 1) == [7]
assert top_k_frequent([5, 5, 5, 1, 1, 2], 2) == [5, 1]
assert top_k_frequent([9, 9, 8, 8, 8, 7], 1) == [8]
assert top_k_frequent([3, 3, 2, 2, 1], 2) == [2, 3]
print("BENCHMARK_OK")