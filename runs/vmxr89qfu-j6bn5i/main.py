import statistics

class AliasAnalysis:
    def __init__(self):
        # Simulação de pontos-to sets para um cenário de loop aninhado
        # p1, p2, p3, p4 acessando regiões distintas ou sobrepostas
        self.points_to = {
            "p1": {"reg_A"}, "p2": {"reg_A"}, 
            "p3": {"reg_B"}, "p4": {"reg_C"}
        }

    def may_alias(self, ptr1, ptr2):
        return not self.points_to[ptr1].isdisjoint(self.points_to[ptr2])

class CostEngine:
    def __init__(self, aa):
        self.aa = aa
        self.base_cost = 10
        self.alias_penalty = 30

    def analyze_nested_loop(self, ptrs):
        """Analisa custos em um loop aninhado (i, j)."""
        costs = []
        for i in ptrs:
            for j in ptrs:
                if i == j: continue
                costs.append(self.alias_penalty if self.aa.may_alias(i, j) else self.base_cost)
        return costs

# Execução e Validação
aa = AliasAnalysis()
engine = CostEngine(aa)
ptrs = ["p1", "p2", "p3", "p4"]
costs = engine.analyze_nested_loop(ptrs)

# Validação estatística: Comparação de variância (Redução de Incerteza)
# Modelo Flat: Assume que tudo é alias (pior caso de incerteza)
flat_costs = [30] * len(costs)
var_flat = statistics.variance(flat_costs) if len(flat_costs) > 1 else 0
var_regiao = statistics.variance(costs)

# Redução de incerteza baseada na variância (Critério: >= 20%)
# Se var_flat é 0, a incerteza já é nula.
reduction = ((var_flat - var_regiao) / var_flat) * 100 if var_flat > 0 else 0

print(f"Custos calculados: {costs}")
print(f"Variância do modelo de regiões: {var_regiao:.2f}")
print(f"Redução de incerteza: {reduction:.2f}%")

# Assertivas de sucesso
assert reduction >= 20.0, f"Redução de incerteza insuficiente: {reduction}%"
assert len([c for c in costs if c == 30]) == 2, "Contagem de alias incorreta"
print("Sucesso: Motor validado em loop aninhado com redução de incerteza > 20%.")