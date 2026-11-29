from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos mais frequentes.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos que em caso de empate na frequência, o valor menor venha primeiro,
    # e o heapq é um min-heap, precisamos que a prioridade seja:
    # 1. Frequência menor (para ser removido se for menor que o k-ésimo)
    # 2. Valor maior (para ser removido se a frequência for igual, pois queremos o menor valor no resultado final)
    # No entanto, o requisito é: "em caso de empate na frequência, o valor menor vem primeiro" no *resultado*.
    # Para o heap, queremos manter os k melhores. O pior candidato a ser mantido é aquele com menor frequência,
    # ou com mesma frequência mas maior valor.
    
    # Estrutura do heap: (frequencia, -valor)
    # Usamos -valor para que, em caso de empate na frequência, o valor maior (mais negativo)
    # seja considerado "maior" pelo min-heap e, portanto, fique mais perto da raiz (e seja removido primeiro se o tamanho exceder k).
    # Isso garante que, se houver empate, o menor valor permaneça no heap.
    
    heap = []
    for num, freq in counts.items():
        # Min-heap baseado em (frequencia, valor)
        # Para priorizar menor valor em caso de empate, usamos (freq, num)
        # Mas queremos manter os K MAIS frequentes.
        # Usaremos um min-heap de tamanho K. Se o novo elemento for melhor que o pior no heap, substituímos.
        # O "pior" elemento no heap é aquele com menor frequência, ou mesma frequência e maior valor.
        
        # Heap: (frequencia, valor)
        # Se freq < heap[0][0], é pior.
        # Se freq == heap[0][0] e num > heap[0][1], é pior (pois queremos o menor valor em caso de empate).
        
        # Para um min-heap de tamanho K que armazena os K melhores:
        # O elemento no topo deve ser o K-ésimo melhor (o pior dos K).
        # Pior = menor frequência, OU mesma frequência e maior valor.
        
        # Heap item: (frequencia, valor)
        if len(heap) < k:
            heapq.heappush(heap, (freq, num))
        else:
            # Comparação: (freq, num) vs heap[0]
            # Se o novo elemento é estritamente melhor que o pior no heap (heap[0]):
            # 1. freq > heap[0][0]
            # 2. freq == heap[0][0] AND num < heap[0][1]
            
            if freq > heap[0][0] or (freq == heap[0][0] and num < heap[0][1]):
                heapq.heapreplace(heap, (freq, num))

    # O heap agora contém os k elementos mais frequentes, mas não necessariamente na ordem final.
    # Precisamos ordenar o resultado:
    # 1. Por frequência (decrescente)
    # 2. Por valor (crescente) em caso de empate
    
    result_tuples = sorted(heap, key=lambda x: (-x[0], x[1]))
    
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