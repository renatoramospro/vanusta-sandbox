class LoopAnalyzer:
    def __init__(self, body_size, branch_cost, iterations):
        self.body_size = body_size
        self.branch_cost = branch_cost
        self.iterations = iterations

    def estimate_unrolled_metrics(self, factor):
        if self.iterations % factor != 0:
            raise ValueError("Fator de desenrolamento deve ser divisor das iterações")
        
        # Tamanho do binário: corpo é replicado F vezes
        new_size = self.body_size * factor
        
        # Overhead de branch: reduzido pelo fator F
        new_branch_overhead = (self.iterations // factor) * self.branch_cost
        
        return {
            "code_size_increase": new_size,
            "branch_overhead": new_branch_overhead,
            "total_ops": (self.body_size * self.iterations) + (self.iterations * self.branch_cost)
        }

# Simulação
analyzer = LoopAnalyzer(body_size=5, branch_cost=2, iterations=100)
original_cost = (100 * 5) + (100 * 2)
unrolled = analyzer.estimate_unrolled_metrics(factor=4)

print(f"Custo Original: {original_cost} ops")
print(f"Custo Unrolled (F=4): {(25 * 20) + (25 * 2)} ops")
print(f"Aumento de tamanho do corpo: {unrolled['code_size_increase']} instruções")