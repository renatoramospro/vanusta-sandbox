def calculate_register_pressure(instructions):
    """
    Calcula a pressão de registradores por instrução.
    instructions: lista de tuplas (nome_instrucao, set_defs, set_uses)
    """
    live = set()
    pressures = []

    # Análise de trás para frente (Backward Analysis)
    for instr, defs, uses in reversed(instructions):
        live = (live - defs) | uses
        pressures.append((instr, len(live), set(live)))
    
    return list(reversed(pressures))

# Exemplo: Bloco com 5 instruções
# i1: a = b + c
# i2: d = a * e
# i3: f = g + h
# i4: i = d + f
# i5: j = i + a
block = [
    ("i1", {"a"}, {"b", "c"}),
    ("i2", {"d"}, {"a", "e"}),
    ("i3", {"f"}, {"g", "h"}),
    ("i4", {"i"}, {"d", "f"}),
    ("i5", {"j"}, {"i", "a"}),
]

results = calculate_register_pressure(block)
for instr, p, live_set in results:
    print(f"Instrução {instr}: Pressão = {p}, Vivos = {live_set}")

# Verificação: A pressão máxima ocorre na i3/i4
max_pressure = max(r[1] for r in results)
assert max_pressure == 3, f"Erro: Esperado pressão 3, obtido {max_pressure}"
print(f"\nPressão máxima detectada: {max_pressure}")