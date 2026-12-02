from collections import Counter
import heapq

def top_k_frequent(nums, k):
    counts = Counter(nums)
    # Usamos um min-heap para manter os k elementos mais frequentes.
    # O heap armazenará tuplas: (frequencia, valor).
    # Como queremos o menor valor primeiro em caso de empate na frequência,
    # e o heapq é um min-heap, a ordem natural (frequencia, valor) funciona:
    # - Menor frequência é priorizada para ser removida (se o heap estiver cheio).
    # - Em caso de empate na frequência, o menor valor é priorizado para ser removido.
    # Isso garante que o heap mantenha os k elementos com maior frequência,
    # e entre os k, o critério de desempate (menor valor primeiro) será respeitado
    # na saída final, pois o heap manterá os maiores.

    # Vamos usar um max-heap conceitualmente, mas implementado com min-heap
    # armazenando (-frequencia, valor) para priorizar maior frequência.
    # Para o desempate (menor valor primeiro), se as frequências forem iguais,
    # queremos que o valor *maior* seja removido primeiro do heap se ele estiver
    # competindo por um dos k slots, mas o requisito é: "em caso de empate na frequência, o valor menor vem primeiro" na SAÍDA.

    # Estratégia correta:
    # 1. Criar uma lista de (frequencia, valor) para todos os itens.
    items = []
    for num, freq in counts.items():
        # Para o heap, queremos priorizar:
        # 1. Maior frequência (negativo)
        # 2. Menor valor (positivo)
        items.append((-freq, num))

    # 2. Ordenar: Primeiro por -freq (crescente -> frequência decrescente),
    # depois por num (crescente -> valor menor primeiro em caso de empate).
    items.sort()

    # 3. Extrair os k primeiros valores
    result = [item[1] for item in items[:k]]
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