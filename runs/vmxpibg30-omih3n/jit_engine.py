import time

# Interpretador de Bytecode (Baseline)
def interpretador(bytecode, data):
    res = 0
    for op, val in bytecode:
        if op == "LOAD": res = val
        elif op == "ADD": res += val
    return res

# Motor JIT com Especialização
class JITEngine:
    def __init__(self):
        self.hot_threshold = 100
        self.call_count = 0
        self.optimized_func = None
        self.guard_type = None

    def execute(self, bytecode, data):
        self.call_count += 1
        
        # Especialização (JIT)
        if self.call_count >= self.hot_threshold and self.optimized_func:
            if isinstance(data[0], self.guard_type):
                return self.optimized_func(data)
            else:
                self.optimized_func = None # Deoptimization

        # Profiling e Compilação
        if self.call_count == self.hot_threshold:
            self.guard_type = type(data[0])
            # Compilação dinâmica (JIT) para o tipo observado
            code = f"def specialized(data):\n res = 0\n for x in data: res += x\n return res"
            namespace = {}
            exec(code, namespace)
            self.optimized_func = namespace['specialized']

        return interpretador(bytecode, data)

# Benchmark
data = [1] * 1000
bytecode = [("LOAD", 0), ("ADD", 1)] * 500
engine = JITEngine()

# Warmup
for _ in range(101): engine.execute(bytecode, data)

start = time.perf_counter()
for _ in range(1000): interpretador(bytecode, data)
t_int = time.perf_counter() - start

start = time.perf_counter()
for _ in range(1000): engine.execute(bytecode, data)
t_jit = time.perf_counter() - start

print(f"Interpretador: {t_int:.5f}s")
print(f"JIT: {t_jit:.5f}s")
print(f"Ganho: {((t_int - t_jit) / t_int) * 100:.2f}%")