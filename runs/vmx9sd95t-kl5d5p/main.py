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
    # então usamos o valor diretamente.
    
    # Estrutura do heap: (frequencia, valor)
    # Para um min-heap, se a frequência for igual, ele compara o valor.
    # Queremos que o elemento com menor frequência seja removido primeiro.
    # Se as frequências forem iguais, queremos que o elemento com maior valor seja removido primeiro (para manter o menor).
    
    # Vamos usar um heap de tamanho k, priorizando a frequência.
    # O elemento de menor prioridade (menor frequência) deve ser o topo.
    # Se as frequências forem iguais, o elemento com maior valor deve ser o topo (para ser substituído pelo menor valor).
    
    min_heap = [] # Armazena (frequencia, valor)
    
    for num, freq in counts.items():
        if len(min_heap) < k:
            # Adiciona (frequencia, valor). O min-heap prioriza menor frequência.
            heapq.heappush(min_heap, (freq, num))
        else:
            # Compara com o menor elemento no heap (topo)
            top_freq, top_val = min_heap[0]
            
            # Condição para substituição:
            # 1. A nova frequência é maior que a frequência do topo.
            # 2. As frequências são iguais, mas o novo valor é menor que o valor do topo.
            #    (Isso garante que se houver empate, o menor valor permaneça no heap).
            if freq > top_freq or (freq == top_freq and num < top_val):
                heapq.heapreplace(min_heap, (freq, num))

    # O heap agora contém os k elementos mais frequentes, mas não na ordem final.
    # Precisamos ordenar:
    # 1. Por frequência (decrescente)
    # 2. Por valor (crescente) em caso de empate
    
    # Extrai os elementos e os converte para (freq, num)
    result_items = list(min_heap)
    
    # Ordena: -freq (decrescente), num (crescente)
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