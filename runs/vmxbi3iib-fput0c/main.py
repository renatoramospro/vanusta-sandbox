from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos com maior frequência.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos que em caso de empate na frequência, o valor menor venha primeiro,
    # e o heapq em Python é um min-heap, precisamos ajustar a prioridade.
    # Para a frequência, queremos manter as maiores, então usamos -frequencia.
    # Para o valor, queremos que o menor venha primeiro em caso de empate de frequência,
    # então usamos o valor diretamente.
    
    # Estrutura do heap: (frequencia, valor)
    # Para um min-heap que simula um top-k (mantendo os k maiores):
    # 1. Se a frequência for menor que a menor no heap, descartamos.
    # 2. Se a frequência for igual, o menor valor deve ser preferido (ou mantido se for menor).
    
    # Vamos usar um min-heap de tamanho k, ordenado por:
    # 1. Frequência (crescente)
    # 2. Valor (crescente)
    
    min_heap = [] # Armazena (frequencia, valor)
    
    for num, freq in counts.items():
        # heapq compara tuplas lexicograficamente: primeiro pelo primeiro elemento, depois pelo segundo.
        # Queremos que o heap mantenha os k elementos com maior frequência.
        # Se o heap tem tamanho k, e a nova frequência é maior que a menor no heap, substituímos.
        # Se a frequência é igual, o menor valor deve ser mantido se for menor que o menor no heap (o que não é o critério principal aqui).
        
        # Critério de ordenação final: (frequencia DESC, valor ASC)
        # No min-heap, queremos que o elemento "pior" (menor frequência, ou maior valor em caso de empate) seja o topo.
        
        # Para simular (frequencia DESC, valor ASC) em um min-heap:
        # Usamos (-freq, valor)
        
        item = (-freq, num)
        
        if len(min_heap) < k:
            heapq.heappush(min_heap, item)
        else:
            # Se o novo item é "melhor" que o pior no heap (o topo), substituímos.
            # O topo é o item com o menor valor de (-freq, num), ou seja, maior freq ou menor num.
            # Como estamos usando -freq, o topo tem a menor -freq (maior freq) ou menor num.
            
            # Se o novo item é lexicograficamente menor que o topo, ele é melhor.
            if item < min_heap[0]:
                heapq.heapreplace(min_heap, item)

    # O heap agora contém os k elementos mais frequentes.
    # Precisamos formatar a saída: lista de valores, ordenados por frequência (decrescente),
    # e em caso de empate, pelo valor (crescente).
    
    # Extraímos os itens e os convertemos para (freq, num)
    result_items = []
    for neg_freq, num in min_heap:
        result_items.append((-neg_freq, num))
        
    # Ordenamos conforme o requisito:
    # 1. Frequência decrescente (-freq)
    # 2. Valor crescente (num)
    result_items.sort(key=lambda x: (-x[0], x[1]))
    
    # Devolvemos apenas os valores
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