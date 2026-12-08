from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos mais frequentes.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos o menor valor primeiro em caso de empate na frequência,
    # e o heap padrão do Python é um min-heap, precisamos ajustar a prioridade.
    # Para manter os k mais frequentes, o heap deve ser ordenado de forma que
    # o elemento "menos desejável" (menor frequência, ou maior valor em empate)
    # seja o topo (root) para ser removido.
    
    # Estrutura do heap: (frequencia, valor)
    # Queremos:
    # 1. Maior frequência no topo (se fosse max-heap)
    # 2. Menor valor em caso de empate (se fosse min-heap)
    
    # Usaremos um min-heap de tamanho k.
    # A prioridade no heap deve ser:
    # 1. Menor frequência (para ser removido se for menor que o k-ésimo)
    # 2. Maior valor (para ser removido em caso de empate de frequência, pois queremos o menor valor primeiro no resultado final)
    
    min_heap = [] # (frequencia, valor)
    
    for num, freq in counts.items():
        # Para o min-heap, queremos que o elemento "pior" (menor frequência, ou maior valor em empate)
        # fique no topo para ser removido.
        # Se freq for menor que o topo, ele entra.
        # Se freq for igual ao topo, mas num for maior que o topo, ele é pior e deve ser removido.
        
        # Usamos (freq, num) diretamente. O min-heap prioriza menor freq, depois menor num.
        # Isso é o oposto do que queremos para a remoção (queremos remover o de maior num em caso de empate).
        
        # Vamos usar (-freq, num) para simular um max-heap em frequência, e manter o min-heap de tamanho k.
        # Heap: (frequencia, -valor) -> Isso é complexo.
        
        # Simplificando: Usar um min-heap de tamanho k, ordenado por (frequencia, valor).
        # Se o heap tem k elementos, e um novo (freq, num) chega:
        # Se freq > heap_min_freq, substitui.
        # Se freq == heap_min_freq, e num < heap_min_num, substitui (pois num é melhor).
        
        # O heap deve ser ordenado por: (frequencia, valor)
        # O topo deve ser o elemento com a menor frequência, ou em caso de empate, o maior valor.
        
        # Estrutura do heap: (frequencia, -valor)
        # Min-heap prioriza menor freq. Se freq empatar, prioriza menor -valor (ou seja, maior valor).
        heapq.heappush(min_heap, (freq, -num))
        
        if len(min_heap) > k:
            heapq.heappop(min_heap)

    # Extrair os resultados do heap. O heap contém os k mais frequentes.
    # O heap está ordenado por (freq, -num).
    # Para o resultado final: mais frequente primeiro, em caso de empate, menor valor primeiro.
    
    # Convertemos para lista e ordenamos conforme o requisito:
    # 1. Decrescente em frequência (-freq)
    # 2. Crescente em valor (num)
    
    result_tuples = [(freq, num) for freq, neg_num in min_heap]
    
    # Ordenação: (-freq, num)
    result_tuples.sort(key=lambda x: (-x[0], x[1]))
    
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