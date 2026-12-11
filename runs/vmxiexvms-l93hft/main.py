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
    # Para min-heap, queremos que o elemento "menor" seja o que queremos remover primeiro
    # se o heap estiver cheio (tamanho k).
    # Queremos manter os k maiores frequências.
    # Se f1 > f2, (f1, v1) deve ter prioridade sobre (f2, v2).
    # Se f1 = f2, e v1 < v2, (f1, v1) deve ter prioridade sobre (f2, v2).
    
    # Usaremos um min-heap de tamanho k, ordenado por:
    # 1. Frequência (crescente) - para manter os k maiores.
    # 2. Valor (crescente) - para desempatar corretamente (menor valor primeiro).
    
    min_heap = [] # Armazena (frequencia, valor)
    
    for num, freq in counts.items():
        # O heap deve ser ordenado primariamente por frequência (menor primeiro)
        # e secundariamente por valor (menor primeiro).
        heapq.heappush(min_heap, (freq, num))
        
    # Ordenar o heap para obter os k maiores
    # Como o heap padrão é um min-heap, precisamos extrair todos e ordenar,
    # ou usar nlargest.
    
    # Usando nlargest para obter os k elementos com maior frequência.
    # A chave de comparação deve ser a frequência, e o desempate pelo valor.
    
    # heapq.nlargest(k, iterable, key=...)
    # A chave deve retornar o valor que queremos maximizar (frequência).
    # Se as frequências forem iguais, o nlargest usa o segundo elemento da tupla
    # (o valor) para desempate, mas queremos que o menor valor venha primeiro
    # no resultado final, não necessariamente no processo de seleção.
    
    # Vamos usar a lógica de ordenação explícita:
    # 1. Frequência (decrescente)
    # 2. Valor (crescente)
    
    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    
    # O resultado deve ser uma lista de valores (nums)
    result = [item[0] for item in sorted_items[:k]]
    
    return result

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