import time

# Interpretador genérico: lida com qualquer tipo, mas tem overhead de dispatch
def interpreter_add(a, b):
    return a + b

# Versão especializada (o "código de máquina" gerado pelo JIT)
# Assume que os tipos são inteiros, eliminando verificações internas
def specialized_add_int(a, b):
    return a + b

class JITEngine:
    def __init__(self):
        self.hot_threshold = 1000
        self.execution_count = 0
        self.is_compiled = False

    def execute(self, a, b):
        self.execution_count += 1
        
        # Simulação de JIT: se o loop for "hot", especializa
        if self.execution_count > self.hot_threshold and not self.is_compiled:
            self.is_compiled = True
            print(f"[JIT] Especializando para tipos: {type(a).__name__}")

        # Guarda de tipo (Type Guard)
        if self.is_compiled and isinstance(a, int) and isinstance(b, int):
            return specialized_add_int(a, b)
        else:
            return interpreter_add(a, b)

# Benchmark
def run_benchmark():
    engine = JITEngine()
    iterations = 10000
    
    # Warm-up
    for _ in range(1000): engine.execute(1, 2)
    
    start = time.perf_counter()
    for i in range(iterations):
        engine.execute(i, i + 1)
    end = time.perf_counter()
    
    return (end - start) * 1000

# Contraexemplo: O custo da interpretação pura sem especialização
def run_pure_interpreter():
    start = time.perf_counter()
    for i in range(10000):
        interpreter_add(i, i + 1)
    end = time.perf_counter()
    return (end - start) * 1000

jit_time = run_benchmark()
pure_time = run_pure_interpreter()

print(f"Tempo Interpretador: {pure_time:.4f}ms")
print(f"Tempo com JIT Especializado: {jit_time:.4f}ms")
print(f"Ganho: {((pure_time - jit_time) / pure_time) * 100:.2f}%")