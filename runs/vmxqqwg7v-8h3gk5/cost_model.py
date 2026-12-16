class VectorCostModel:
    def __init__(self, vf=8, mem_latency=10, alu_latency=1):
        self.vf = vf
        self.mem_latency = mem_latency
        self.alu_latency = alu_latency

    def estimate_speedup(self, num_ops, num_mem_accesses):
        # Custo Escalar: cada op e cada acesso custam 1 ciclo (simplificado)
        scalar_cost = num_ops * self.alu_latency + num_mem_accesses * self.mem_latency
        
        # Custo Vetorial: ops são divididas pelo VF, mas mem pode ter overhead
        # Se mem_accesses for alto, o ganho é limitado pela largura de banda
        vector_cost = (num_ops * self.alu_latency / self.vf) + (num_mem_accesses * self.mem_latency)
        
        speedup = scalar_cost / vector_cost
        return speedup

# Teste com Kernel de Alta Intensidade (muitas ops, pouco acesso)
model = VectorCostModel(vf=8)
high_intensity = model.estimate_speedup(num_ops=100, num_mem_accesses=2)
print(f"Speedup Alta Intensidade: {high_intensity:.2f}x")

# Teste com Kernel de Baixa Intensidade (muito acesso, pouca op)
low_intensity = model.estimate_speedup(num_ops=2, num_mem_accesses=10)
print(f"Speedup Baixa Intensidade: {low_intensity:.2f}x")

# Contraexemplo: Por que a heurística simples falha se ignorar overhead?
# Se o overhead de vetorização for alto, o speedup pode ser < 1.0
def estimate_with_overhead(ops, mem, overhead=5):
    return (ops + mem) / ((ops/8) + mem + overhead)

print(f"Speedup com Overhead: {estimate_with_overhead(2, 10):.2f}x")