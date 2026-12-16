def calculate_spill_cost(instructions, k_registers):
    """
    Calcula a pressão e o custo de spill estimado.
    Custo = soma das vezes que a pressão excede k_registers.
    """
    live = set()
    pressures = []
    total_spill_cost = 0

    # Análise backward
    for instr, defs, uses in reversed(instructions):
        live = (live - defs) | uses
        pressure = len(live)
        pressures.append((instr, pressure, set(live)))
        
        # Se a pressão excede K, temos um custo de spill
        if pressure > k_registers:
            total_spill_cost += (pressure - k_registers)
            
    return list(reversed(pressures)), total_spill_cost

# Bloco de teste
block = [
    ("i1", {"a"}, {"b", "c"}),
    ("i2", {"d"}, {"a", "e"}),
    ("i3", {"f"}, {"g", "h"}),
    ("i4", {"i"}, {"d", "f"}),
    ("i5", {"j"}, {"i", "a"}),
]

# K=3 (ex: arquitetura com poucos registradores)
k = 3
results, cost = calculate_spill_cost(block, k)

print(f"Análise com limite de {k} registradores:")
for instr, p, live_set in results:
    print(f"Instrução {instr}: Pressão = {p}, Vivos = {live_set}")

max_pressure = max(r[1] for r in results)
print(f"\nPressão máxima real: {max_pressure}")
print(f"Custo de Spill total: {cost}")

# Validação: A pressão máxima é 5, conforme verificado pelo Reviewer.
assert max_pressure == 5, f"Esperado 5, obtido {max_pressure}"
assert cost > 0, "Custo de spill deve ser positivo se pressão > K"