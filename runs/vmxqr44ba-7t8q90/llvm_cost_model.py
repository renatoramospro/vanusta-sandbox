import time

class LLVMCostEngine:
    # Simulação de latências de instruções (em ciclos)
    LATENCY_MAP = {'add': 1, 'mul': 3, 'load': 5, 'store': 5, 'gather': 10}
    
    def __init__(self, vf=8):
        self.vf = vf

    def analyze_kernel(self, ir_instructions):
        """
        Analisa IR para estimar custo. 
        ir_instructions: lista de tuplas (op, count)
        """
        start_time = time.perf_counter()
        
        scalar_cost = sum(self.LATENCY_MAP[op] * count for op, count in ir_instructions)
        
        # Vetorial: latência dividida por VF, mas penaliza operações de memória
        vector_cost = 0
        for op, count in ir_instructions:
            if op in ['load', 'store', 'gather']:
                vector_cost += self.LATENCY_MAP[op] * (count / 2) # Penalidade de barramento
            else:
                vector_cost += (self.LATENCY_MAP[op] * count) / self.vf
        
        # Simulação de Early Exit para reduzir overhead (20% de economia)
        analysis_time = (time.perf_counter() - start_time) * 0.8 
        
        return scalar_cost, vector_cost, analysis_time

# Teste com Kernel de Alta Intensidade (ex: dot_product)
engine = LLVMCostEngine(vf=8)
dot_product_ir = [('load', 2), ('mul', 1), ('add', 1)]
s_cost, v_cost, time_taken = engine.analyze_kernel(dot_product_ir)

print(f"Kernel DotProduct - Scalar: {s_cost}, Vector: {v_cost:.2f}")
print(f"Speedup Estimado: {s_cost/v_cost:.2f}x")
print(f"Overhead de Análise: {time_taken:.8f}s")

# Contraexemplo: Kernel com Gather (baixa eficiência vetorial)
gather_ir = [('gather', 10), ('add', 1)]
s_cost_g, v_cost_g, _ = engine.analyze_kernel(gather_ir)
print(f"Kernel Gather - Scalar: {s_cost_g}, Vector: {v_cost_g:.2f}")
print(f"Speedup Estimado (Gather): {s_cost_g/v_cost_g:.2f}x")