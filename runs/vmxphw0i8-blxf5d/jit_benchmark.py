import time
import numba
import numpy as np

# 1. Interpretador (Baseline): Despacho dinâmico do CPython
def interpretador_loop(data):
    res = 0
    for x in data:
        res += x
    return res

# 2. JIT (Numba): Especialização de tipos e unboxing (código nativo)
@numba.jit(nopython=True)
def jit_specialized(data):
    res = 0
    for x in data:
        res += x
    return res

# 3. Motor com Guarda O(1)
def engine(data):
    # Guarda O(1): Verifica apenas o primeiro elemento (amostragem)
    # Em um JIT real, isso seria uma guarda de tipo no início do bloco
    if len(data) > 0 and isinstance(data[0], (int, float)):
        return jit_specialized(np.array(data))
    return interpretador_loop(data)

# Benchmark
data = [float(i) for i in range(1_000_000)]

# Warmup para JIT
jit_specialized(np.array(data[:10]))

start = time.perf_counter()
interpretador_loop(data)
t_int = time.perf_counter() - start

start = time.perf_counter()
engine(data)
t_jit = time.perf_counter() - start

print(f"Interpretador: {t_int:.5f}s")
print(f"JIT (Numba): {t_jit:.5f}s")
print(f"Ganho: {((t_int - t_jit) / t_int) * 100:.2f}%")