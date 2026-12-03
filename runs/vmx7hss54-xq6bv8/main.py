from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos mais frequentes.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos o menor valor primeiro em caso de empate na frequência,
    # e o heap padrão do Python é um min-heap, precisamos ajustar a prioridade.
    # Para priorizar maior frequência e menor valor em caso de empate:
    # - Frequência: queremos que o menor elemento no heap seja o de menor frequência entre os k.
    # - Valor: em caso de empate na frequência, queremos que o valor maior seja removido primeiro (ou seja, fique mais para fora do top k).
    # Estrutura do heap: (frequencia, valor)
    # Se usarmos (frequencia, valor), o min-heap prioriza menor frequência, e em caso de empate, menor valor.
    # Queremos: maior frequência, e em caso de empate, menor valor.

    # Vamos usar um heap de tamanho k.
    # Para manter os k mais frequentes, o heap deve ser ordenado pelo critério de descarte:
    # 1. Menor frequência (para ser removido).
    # 2. Maior valor (em caso de empate na frequência, o maior valor deve ser removido primeiro, pois o menor valor deve ser mantido).
    
    # Heap: (frequencia, -valor) -> Isso não funciona bem com o critério de desempate.
    
    # Critério de ordenação desejado (do mais frequente para o menos):
    # 1. Frequência (decrescente)
    # 2. Valor (crescente)
    
    # Para usar um min-heap de tamanho k, o elemento "pior" (o que deve ser removido) deve ser o menor no heap.
    # O pior elemento é aquele com menor frequência, ou, se frequências iguais, o maior valor.
    # Heap element: (frequencia, -valor)
    # Min-heap prioriza: menor frequência, e em caso de empate, menor -valor (ou seja, maior valor).
    
    min_heap = []
    for num, freq in counts.items():
        # Elemento no heap: (frequencia, -num)
        # Se freq1 < freq2, (freq1, -num1) < (freq2, -num2) -> freq1 é menor, será removido. (Correto)
        # Se freq1 == freq2, (freq1, -num1) < (freq1, -num2) se -num1 < -num2, ou seja, num1 > num2.
        # Se num1 > num2, o heap prioriza (freq1, -num1) como menor. Isso significa que o maior valor (num1) é removido primeiro em caso de empate. (Correto)
        
        heapq.heappush(min_heap, (freq, -num))
        
        if len(min_heap) > k:
            heapq.heappop(min_heap)
            
    # Extrair os resultados do heap
    result = []
    while min_heap:
        freq, neg_num = heapq.heappop(min_heap)
        result.append(-neg_num)
        
    # O heap extrai na ordem do menor elemento (pior candidato).
    # Precisamos inverter a ordem para obter do mais frequente para o menos,
    # e garantir que o desempate (menor valor primeiro) seja respeitado.
    
    # O heap garante que os k elementos restantes são os corretos.
    # Se extrairmos todos, eles virão em ordem crescente de (frequencia, -valor).
    # Ex: (2, -5) < (2, -10) -> 5 > 10. O heap prioriza o maior valor.
    # Isso significa que a ordem de extração do heap é: menor frequência, e em caso de empate, maior valor.
    
    # Para obter a ordem desejada (mais frequente -> menos frequente; empate -> menor valor):
    # 1. Ordenar os elementos do heap (que são os k corretos)
    final_list = []
    for freq, neg_num in min_heap:
        final_list.append((-neg_num, freq))
        
    # Ordenar: por frequência (decrescente), depois por valor (crescente)
    final_list.sort(key=lambda x: (-x[1], x[0]))
    
    return [item[0] for item in final_list]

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