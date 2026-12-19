# Contraexemplo: Otimização incorreta se ignorar redefinição
def naive_cse(instructions):
    # Erro: não limpa o cache quando uma variável é redefinida
    cache = {}
    result = []
    for target, op1, op, op2 in instructions:
        expr = f"{op1} {op} {op2}"
        if expr in cache:
            result.append((target, '=', cache[expr]))
        else:
            cache[expr] = target
            result.append((target, op1, op, op2))
    return result

instructions = [
    ('t1', 'a', '+', 'b'),
    ('a', '=', '5'), # 'a' mudou!
    ('t2', 'a', '+', 'b') # Esta soma é DIFERENTE da primeira
]

optimized = naive_cse(instructions)
print(f"Resultado incorreto: {optimized[2]}")
# A lógica ingênua diria que t2 = t1, o que está semanticamente errado.