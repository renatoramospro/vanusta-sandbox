def merge_intervals(intervals):
    if not intervals:
        return []

    intervals.sort(key=lambda x: x[0])

    merged = []
    current_start, current_end = intervals[0]

    for i in range(1, len(intervals)):
        next_start, next_end = intervals[i]

        # Se o próximo intervalo se sobrepõe ou toca o atual
        if next_start <= current_end:
            # Atualiza o fim para o máximo dos dois
            current_end = max(current_end, next_end)
        else:
            # Não há sobreposição, adiciona o intervalo atual ao resultado
            merged.append([current_start, current_end])
            # Inicia um novo intervalo atual
            current_start, current_end = next_start, next_end

    # Adiciona o último intervalo processado
    merged.append([current_start, current_end])

    return merged

# --- testes do benchmark (não fazem parte da resposta) ---
assert merge_intervals([]) == []
assert merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
assert merge_intervals([[1, 4], [4, 5]]) == [[1, 5]]
assert merge_intervals([[5, 6], [1, 2], [2, 3]]) == [[1, 3], [5, 6]]
assert merge_intervals([[1, 10], [2, 3], [4, 5]]) == [[1, 10]]
print("BENCHMARK_OK")