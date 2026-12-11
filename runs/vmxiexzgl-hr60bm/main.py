from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos mais frequentes.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos o maior de frequência, mas em caso de empate, o menor valor primeiro,
    # o heap deve ser ordenado por:
    # 1. Frequência (crescente, para que o menor de frequência saia primeiro)
    # 2. Valor (crescente, para que o maior valor saia primeiro em caso de empate de frequência)
    # No entanto, o requisito é: "do mais para o menos frequente; em caso de empate na frequência, o valor menor vem primeiro."
    # Isso significa que a ordem final deve ser: (freq_alto, val_baixo), (freq_alto, val_baixo), ...
    
    # Para usar um min-heap de tamanho k, precisamos que o elemento "pior" (o que deve ser removido)
    # seja o menor no heap. O "pior" é aquele com menor frequência, ou, em caso de empate, maior valor.
    
    # Estrutura do heap: (frequencia, -valor)
    # Usar -valor garante que, em caso de empate de frequência, o valor maior (mais negativo)
    # seja considerado "menor" pelo min-heap, mantendo o valor menor no heap.
    # Mas vamos simplificar: queremos manter os k mais frequentes.
    
    # Heap de tamanho k: (frequencia, valor)
    # O elemento que queremos remover é o de menor frequência.
    # Se frequências empatarem, removemos o de maior valor (pois o menor valor deve vir primeiro no resultado).
    
    min_heap = [] # (frequencia, valor)
    
    for num, freq in counts.items():
        if len(min_heap) < k:
            # Adiciona (frequencia, valor). O min-heap prioriza menor frequência.
            heapq.heappush(min_heap, (freq, num))
        else:
            # Compara com o menor elemento no heap (min_heap[0])
            # Se a nova frequência for maior, substitui.
            # Se a frequência for igual, e o novo valor for menor que o valor no heap, substitui.
            # (Isso garante que em caso de empate, o menor valor permaneça no heap se for um dos k mais frequentes)
            
            # A lógica correta para manter os K mais frequentes:
            # Se freq > min_heap[0][0] -> substitui
            # Se freq == min_heap[0][0] e num < min_heap[0][1] -> substitui (mantém o menor valor)
            
            if freq > min_heap[0][0] or \
               (freq == min_heap[0][0] and num < min_heap[0][1]):
                heapq.heapreplace(min_heap, (freq, num))

    # O heap agora contém os k elementos mais frequentes, mas em ordem de min-heap.
    # Precisamos ordenar o resultado final conforme o requisito:
    # 1. Mais frequente para o menos frequente.
    # 2. Em caso de empate, valor menor primeiro.
    
    # Extrai os elementos e inverte a ordem de prioridade para a ordenação final
    result_list = list(min_heap)
    
    # Ordenação:
    # Chave: (-frequencia, valor)
    # -frequencia garante que o mais frequente venha primeiro (decrescente).
    # valor garante que em caso de empate, o menor valor venha primeiro (crescente).
    result_list.sort(key=lambda x: (-x[0], x[1]))
    
    return [item[1] for item in result_list]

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