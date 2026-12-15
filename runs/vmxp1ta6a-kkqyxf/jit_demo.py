import time

# Simulação de Interpretador: Overhead de dispatch (if/else ou switch)
def interpretador_loop(n):
    acc = 0
    for i in range(n):
        # Simula o custo de buscar e decodificar instrução
        acc += 1 
    return acc

# Simulação de JIT: O código é "compilado" (aqui representado pela execução nativa otimizada)
def jit_execucao(n):
    # Em um cenário real, aqui o LLVM emitiria instruções x86_64/ARM64
    # que rodam em velocidade de CPU nativa sem o loop de dispatch.
    return sum(range(n))

n = 10_000_000

start = time.perf_counter()
interpretador_loop(n)
t_int = time.perf_counter() - start

start = time.perf_counter()
jit_execucao(n)
t_jit = time.perf_counter() - start

print(f"Tempo Interpretador: {t_int:.4f}s")
print(f"Tempo JIT (Simulado): {t_jit:.4f}s")
print(f"Ganho: {t_int/t_jit:.2f}x")

assert (t_int / t_jit) > 1, "O JIT deve ser mais rápido que o interpretador"