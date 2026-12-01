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
    # Usamos -valor para que, em caso de empate na frequência (primeiro elemento igual),
    # o heap priorize o maior valor (menor -valor), mantendo assim os menores valores no topo (mais próximos de serem removidos)
    # se a frequência for a mesma.
    
    # Vamos usar um min-heap de tamanho k, onde o elemento no topo é o "pior" dos k atuais.
    # O "pior" é aquele com menor frequência, ou com mesma frequência e maior valor.
    
    min_heap = [] # (frequencia, valor)
    
    for num, freq in counts.items():
        # Para o min-heap, a ordem de prioridade deve ser:
        # 1. Frequência (menor é pior)
        # 2. Valor (maior é pior, pois queremos o menor em caso de empate)
        # Usamos (freq, num) no heap. Se freq for igual, o heap compara 'num'.
        # Se num for maior, ele é considerado "maior" no heap e pode ser removido se o heap estiver cheio.
        
        if len(min_heap) < k:
            heapq.heappush(min_heap, (freq, num))
        else:
            # Compara o elemento atual (freq, num) com o topo (min_freq, min_num)
            if (freq, num) > min_heap[0]:
                heapq.heapreplace(min_heap, (freq, num))

    # O heap agora contém os k elementos mais frequentes.
    # Precisamos ordenar o resultado: do mais frequente para o menos, e em caso de empate, o menor valor primeiro.
    
    # Extrai os elementos e os converte para tuplas (freq, num)
    result_items = list(min_heap)
    
    # Ordenação:
    # 1. Por frequência (decrescente: -freq)
    # 2. Por valor (crescente: num)
    result_items.sort(key=lambda x: (-x[0], x[1]))
    
    # Retorna apenas os valores
    return [item[1] for item in result_items]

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