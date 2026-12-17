import time

# Simulação de um motor de Value Profiling
class ValueProfiler:
    def __init__(self):
        self.history = {}

    def observe(self, key, value):
        self.history[key] = self.history.get(key, {}).get(value, 0) + 1

    def get_frequent_value(self, key, threshold=0.8):
        total = sum(self.history.get(key, {}).values())
        if total == 0: return None
        for val, count in self.history.get(key, {}).items():
            if count / total >= threshold:
                return val
        return None

def benchmark():
    data = [10, 20, 30, 40, 50]
    multiplier = 2 # Constante frequente detectada
    
    # Versão Genérica
    start = time.perf_counter()
    res_gen = [x * multiplier for x in data for _ in range(100000)]
    end_gen = time.perf_counter()
    
    # Versão Especializada (Motor detectou que multiplier é 2)
    start_spec = time.perf_counter()
    res_spec = [x << 1 for x in data for _ in range(100000)]
    end_spec = time.perf_counter()
    
    print(f"Genérico: {end_gen - start:.5f}s")
    print(f"Especializado: {end_spec - start_spec:.5f}s")
    
    # Verificação de Corretude
    assert res_gen == res_spec
    print("Corretude verificada: Resultados idênticos.")

if __name__ == "__main__":
    benchmark()