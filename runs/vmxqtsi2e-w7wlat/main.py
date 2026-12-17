def mean(data):
    return sum(data) / len(data)

class CFGAnalyzer:
    def __init__(self, dispatcher_cost=5, alpha=1, beta=2):
        self.dispatcher_cost = dispatcher_cost
        self.alpha = alpha
        self.beta = beta

    def is_flattened(self, block_instructions, real_latency):
        # Detecta flattening se o custo real for significativamente maior que o modelo linear
        linear_est = self.alpha * len(block_instructions) + self.beta
        return real_latency > (linear_est + self.dispatcher_cost)

    def linear_model(self, block_instructions):
        return self.alpha * len(block_instructions) + self.beta

    def flattened_model(self, block_instructions):
        # O custo do dispatcher é somado ao custo linear
        return (self.alpha * len(block_instructions)) + self.dispatcher_cost

def run_experiment():
    # Simulação de medições reais (ex: ciclos de clock)
    # Blocos: [instruções], latência_real
    data = [
        ([1, 2], 7),
        ([1, 2, 3, 4], 9),
        ([1], 6)
    ]
    
    analyzer = CFGAnalyzer(dispatcher_cost=5)
    
    linear_preds = []
    flat_preds = []
    real_values = []
    
    for instructions, real in data:
        linear_preds.append(analyzer.linear_model(instructions))
        flat_preds.append(analyzer.flattened_model(instructions))
        real_values.append(real)
        
        # Validação da detecção
        detected = analyzer.is_flattened(instructions, real)
        print(f"Bloco com {len(instructions)} inst: Flattened={detected}")

    mae_linear = mean([abs(p - r) for p, r in zip(linear_preds, real_values)])
    mae_flat = mean([abs(p - r) for p, r in zip(flat_preds, real_values)])
    
    reduction = ((mae_linear - mae_flat) / mae_linear) * 100
    
    print(f"MAE Modelo Linear: {mae_linear:.2f}")
    print(f"MAE Modelo Flattened: {mae_flat:.2f}")
    print(f"Redução de Erro: {reduction:.2f}%")
    
    # Critérios de sucesso
    assert reduction >= 15.0, "Falha: Redução de erro insuficiente"
    assert mae_flat < (0.05 * mean(real_values)), "Falha: Erro absoluto > 5% da média"

if __name__ == "__main__":
    run_experiment()