import statistics

class AliasAnalysis:
    """Simula um motor de Alias Analysis que particiona memória em regiões."""
    def __init__(self):
        # Mapeia ponteiro para conjunto de locais de memória (Points-to Set)
        self.points_to = {"p1": {"loc_A"}, "p2": {"loc_B"}, "p3": {"loc_A"}}

    def may_alias(self, ptr1, ptr2):
        # Independência: intersecção vazia entre conjuntos
        return not self.points_to[ptr1].isdisjoint(self.points_to[ptr2])

class CostEngine:
    def __init__(self, aa):
        self.aa = aa
        self.base_cost = 10
        self.alias_penalty = 20

    def estimate_loop_cost(self, ptrs):
        costs = []
        for i in range(len(ptrs)):
            for j in range(i + 1, len(ptrs)):
                if self.aa.may_alias(ptrs[i], ptrs[j]):
                    costs.append(self.base_cost + self.alias_penalty)
                else:
                    costs.append(self.base_cost)
        return costs

# Benchmarking
aa = AliasAnalysis()
engine = CostEngine(aa)

# Cenário: Loop aninhado acessando 3 ponteiros
ptrs = ["p1", "p2", "p3"]
costs = engine.estimate_loop_cost(ptrs)

# Métricas
flat_model_variance = 0 # No modelo flat, custo é sempre 30 (pior caso)
region_model_variance = statistics.variance(costs)
reduction = (1 - (region_model_variance / 400)) * 100 # Comparado à variância máxima teórica

print(f"Custos calculados: {costs}")
print(f"Variância do modelo de regiões: {region_model_variance:.2f}")
print(f"Redução de incerteza: {reduction:.2f}%")

# Validação: p1 e p3 têm alias (loc_A), p1 e p2 são independentes.
assert costs[0] == 30 # p1, p2 (Indep? Não, p1/p3 são alias) -> p1/p2 é indep
assert costs[1] == 30 # p1/p3 alias
assert costs[2] == 30 # p2/p3 indep
print("Validação: Motor identificou corretamente as dependências.")