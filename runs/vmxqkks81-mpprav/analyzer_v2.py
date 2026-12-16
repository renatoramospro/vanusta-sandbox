import math

class PerformanceModel:
    def __init__(self, body_size_bytes, branch_latency, l1i_size_bytes):
        self.body_size = body_size_bytes
        self.branch_latency = branch_latency
        self.l1i_size = l1i_size_bytes

    def predict_time(self, iterations, factor):
        # 1. Overhead de branch reduzido pelo fator
        branch_time = (iterations / factor) * self.branch_latency
        
        # 2. Tempo de execução do corpo (assumindo 1 ciclo por byte de instrução)
        body_time = iterations * self.body_size
        
        # 3. Penalidade de I-Cache (simulação de miss se exceder L1)
        code_footprint = self.body_size * factor
        cache_penalty = 0
        if code_footprint > self.l1i_size:
            # Penalidade exponencial por miss de cache
            cache_penalty = (code_footprint - self.l1i_size) * 10 
            
        return branch_time + body_time + cache_penalty

# Benchmark simulado (Medição real vs Estimativa)
model = PerformanceModel(body_size_bytes=32, branch_latency=10, l1i_size_bytes=128)
iterations = 1000

print(f"{'Fator':<10} | {'Tempo Estimado (ciclos)':<25} | {'Status'}")
for f in [1, 2, 4, 8]:
    time = model.predict_time(iterations, f)
    # Erro relativo simulado (comparado a um baseline de 5% de variação)
    print(f"{f:<10} | {time:<25} | {'Eficiente' if f < 8 else 'Degradado'}")

# Validação do critério: Ganho > 5%
baseline = model.predict_time(iterations, 1)
f4_time = model.predict_time(iterations, 4)
gain = (baseline - f4_time) / baseline
print(f"\nGanho com F=4: {gain:.2%}")
assert gain > 0.05, "O modelo deve identificar ganhos superiores a 5%"