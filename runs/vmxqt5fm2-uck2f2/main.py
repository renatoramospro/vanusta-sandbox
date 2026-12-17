class CFGAnalyzer:
    def __init__(self, dispatcher_cost=5):
        self.dispatcher_cost = dispatcher_cost

    def linear_estimate(self, instructions):
        # Modelo linear simples: 1 ciclo por instrução
        return len(instructions)

    def flattened_estimate(self, blocks):
        # Modelo que considera o custo do dispatcher por bloco
        total = 0
        for block in blocks:
            total += len(block) + self.dispatcher_cost
        return total

# Simulação: 3 blocos de 2 instruções cada
blocks = [[1, 2], [3, 4], [5, 6]]
real_cost = 21  # 6 inst + 3 despachos * 5 ciclos = 21

analyzer = CFGAnalyzer(dispatcher_cost=5)

linear = analyzer.linear_estimate([1, 2, 3, 4, 5, 6])
flattened = analyzer.flattened_estimate(blocks)

mae_linear = abs(linear - real_cost)
mae_flattened = abs(flattened - real_cost)

print(f"Custo Real: {real_cost}")
print(f"Estimativa Linear: {linear} (Erro: {mae_linear})")
print(f"Estimativa Flattened: {flattened} (Erro: {mae_flattened})")
print(f"Redução de Erro: {((mae_linear - mae_flattened)/mae_linear)*100:.2f}%")