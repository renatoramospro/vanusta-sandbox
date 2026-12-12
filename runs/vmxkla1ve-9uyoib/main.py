from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos com maior frequência.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos que em caso de empate na frequência, o valor menor venha primeiro,
    # e o heapq é um min-heap, precisamos ajustar a prioridade.
    # Para a frequência, queremos manter os maiores, então usamos -frequencia.
    # Para o valor, queremos que o menor venha primeiro em caso de empate,
    # mas o heap prioriza o primeiro elemento. Se usarmos (f, v), o menor f vem primeiro.
    # Se usarmos (-f, v), o maior f (menor -f) vem primeiro.
    # Se -f for igual, o menor v vem primeiro. Isso atende a ambos os critérios.

    # Construímos um heap de tamanho k, priorizando (-frequencia, valor)
    heap = []
    for num, freq in counts.items():
        # O item a ser comparado no heap é (-freq, num)
        item = (-freq, num)
        if len(heap) < k:
            heapq.heappush(heap, item)
        else:
            # Se o novo item é "maior" (menos negativo ou mesmo negativo mas maior valor)
            # que o menor no heap (heap[0]), substituímos.
            # Como queremos os K MAIORES, o heap deve manter os K melhores.
            # O menor elemento no heap (heap[0]) é o pior dos K atuais.
            # Se o novo item é melhor que heap[0], substituímos.
            if item < heap[0]:
                heapq.heapreplace(heap, item)

    # Extrair os valores do heap e ordenar de forma descendente pela frequência
    # O heap está ordenado pelo critério (-f, v).
    # Para a saída, precisamos: 1. Mais frequente primeiro. 2. Em empate, menor valor primeiro.
    # O heap já garante que o menor (-f, v) está no topo.
    # Se extrairmos todos, eles sairão em ordem crescente de (-f, v).
    # Ex: (-5, 1) < (-5, 2) < (-4, 3)
    # Isso significa: Frequência 5, Valor 1 -> Frequência 5, Valor 2 -> Frequência 4, Valor 3
    # Isso é exatamente a ordem desejada (mais frequente primeiro, em caso de empate, menor valor primeiro).

    result = [num for neg_freq, num in heap]
    
    # O heap não garante a ordem final de saída, apenas que ele contém os K melhores.
    # Precisamos ordenar o conteúdo do heap de acordo com os requisitos:
    # 1. Frequência decrescente
    # 2. Valor crescente (em caso de empate)
    
    # Convertemos o heap para uma lista e ordenamos
    final_list = sorted(heap, key=lambda x: (-x[0], x[1]))
    
    return [num for neg_freq, num in final_list]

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