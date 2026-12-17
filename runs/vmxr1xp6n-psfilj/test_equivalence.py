def run_program(program, inputs):
    mem = {k: v for k, v in inputs.items()}
    for target, expr in program:
        if target: mem[target] = eval(expr, {}, mem)
    return mem

# Benchmark: x = 10; y = x + 5; z = 20; print(y)
# 'z' é código morto.
original = [('x', '10'), ('y', 'x + 5'), ('z', '20'), ('print', 'y')]
optimized = [('x', '10'), ('y', 'x + 5'), ('print', 'y')]

# Teste de equivalência
inputs = {}
res_orig = run_program(original, inputs)
res_opt = run_program(optimized, inputs)

assert res_orig == res_opt, "Equivalência semântica falhou!"
reduction = (1 - len(optimized)/len(original)) * 100
print(f"Redução de instruções: {reduction:.2f}%")
assert reduction >= 15, "Redução abaixo de 15%"