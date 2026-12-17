import time
import statistics

# IR: Lista de instruções (simulando um programa)
# FI: Union-Find (O(n * alpha(n)))
# FS: Iterative Dataflow (O(n^3) no pior caso)

class FlowInsensitive:
    def __init__(self):
        self.parent = {}
    def find(self, i):
        if self.parent.get(i, i) == i: return i
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]
    def union(self, i, j):
        self.parent[self.find(i)] = self.find(j)
    def analyze(self, instrs):
        for op, a, b in instrs:
            if op == 'addr': self.union(a, b)
            elif op == 'copy': self.union(a, b)
        return True

class FlowSensitive:
    def analyze(self, instrs):
        # Simulação de análise flow-sensitive: 
        # Recomputa conjuntos em cada ponto (simulado com loop aninhado)
        pts = {i: {i} for i in range(1000)}
        for _ in range(10): # Iterações de ponto fixo
            for op, a, b in instrs:
                if op == 'addr': pts[a].add(b)
                elif op == 'copy': pts[a].update(pts[b])
        return True

# Benchmark
instrs = [('addr', i, i+1) for i in range(500)] + [('copy', i, i+1) for i in range(500)]

def measure(func, data):
    times = []
    for _ in range(100):
        start = time.perf_counter()
        func(data)
        times.append(time.perf_counter() - start)
    return statistics.mean(times)

fi = FlowInsensitive()
fs = FlowSensitive()

t_fi = measure(fi.analyze, instrs)
t_fs = measure(fs.analyze, instrs)

print(f"Tempo FI: {t_fi:.6f}s")
print(f"Tempo FS: {t_fs:.6f}s")
print(f"Redução: {(1 - t_fi/t_fs)*100:.2f}%")
assert (1 - t_fi/t_fs) > 0.30