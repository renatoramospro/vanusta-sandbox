import time

# O "Interpretador" simula o custo de dispatch de bytecode
def interpretador_loop(data):
    result = 0
    for item in data:
        # Simula o overhead de verificar o tipo e despachar a operação
        if isinstance(item, int):
            result += item
        else:
            result += 0
    return result

# O "JIT" compila um bloco de código especializado (sem verificações)
class JITCompiler:
    def __init__(self):
        self.optimized_func = None
        self.guard_type = None

    def compile(self, sample):
        self.guard_type = type(sample)
        # "Compilação": cria uma função que assume o tipo, sem checks internos
        def specialized(data):
            res = 0
            for x in data:
                res += x # Operação direta, sem isinstance
            return res
        self.optimized_func = specialized

    def execute(self, data):
        # Guarda de tipo: se o tipo mudar, fazemos o "deoptimization"
        if not self.optimized_func or not all(isinstance(x, self.guard_type) for x in data):
            return interpretador_loop(data)
        return self.optimized_func(data)

# Benchmark
data_int = [i for i in range(100000)]
jit = JITCompiler()
jit.compile(data_int[0])

# Medição
start = time.perf_counter()
for _ in range(10): interpretador_loop(data_int)
t1 = time.perf_counter() - start

start = time.perf_counter()
for _ in range(10): jit.execute(data_int)
t2 = time.perf_counter() - start

print(f"Interpretador: {t1:.5f}s")
print(f"JIT Especializado: {t2:.5f}s")
print(f"Ganho: {((t1 - t2) / t1) * 100:.2f}%")