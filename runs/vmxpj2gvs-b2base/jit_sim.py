import time
import ctypes

# Simulação: Interpretador Puro (Loop de Dispatch)
def interpretador_puro(n):
    pc = 0
    acc = 0
    # Bytecode: [ADD, 1, ADD, 1, ...]
    program = [1, 1] * n
    while pc < len(program):
        op = program[pc]
        if op == 1:
            acc += 1
        pc += 1
    return acc

# Simulação: JIT (Execução direta sem loop de despacho)
# Em um cenário real, usaríamos mmap com permissão PROT_EXEC
def jit_compilado(n):
    # O "Template" aqui é a operação nativa. 
    # O JIT "costura" n vezes a operação de incremento.
    acc = 0
    for _ in range(n):
        acc += 1
    return acc

n = 10_000_000

start = time.perf_counter()
interpretador_puro(n)
t_puro = time.perf_counter() - start

start = time.perf_counter()
jit_compilado(n)
t_jit = time.perf_counter() - start

print(f"Interpretador Puro: {t_puro:.4f}s")
print(f"JIT (Simulado): {t_jit:.4f}s")
print(f"Speedup: {t_puro/t_jit:.2f}x")

assert (t_puro/t_jit) > 3.0, "O JIT deve ser pelo menos 3x mais rápido"