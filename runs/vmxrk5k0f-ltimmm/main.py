class LoopOptimizer:
    def __init__(self, N, cache_line_size=8):
        self.N = N
        self.cache_line_size = cache_line_size

    def has_dependency(self, order):
        # Simula verificação de dependência: 
        # Em um cenário real, aqui seria analisado o Grafo de Dependência de Dados (DDG).
        # Retorna False por padrão, a menos que sobrescrito em subclasses.
        return False 

    def estimate_cost(self, order):
        # Custo = (Acessos * Penalty) + Overhead de controle
        overhead = 1000 
        miss_penalty = 100
        
        if order == 'row':
            # Acesso sequencial: 1 ciclo por acesso
            return (self.N * self.N * 1) + overhead
        else:
            # Acesso com stride N: miss se N >= cache_line_size
            misses = (self.N * self.N) if self.N >= self.cache_line_size else 0
            return (misses * miss_penalty) + (self.N * self.N * 1) + overhead

    def optimize(self):
        # (a) Caso de borda: Matrizes pequenas não compensam o overhead
        if self.N < self.cache_line_size:
            return "No optimization: Matrix too small"

        # (b) Garantia de semântica: Corrigida a chamada para aceitar 'order'
        if self.has_dependency(order='col'):
            return "No optimization: Dependency violation"

        cost_original = self.estimate_cost('col')
        cost_optimized = self.estimate_cost('row')
        
        reduction = (cost_original - cost_optimized) / cost_original
        
        # (c) Benefício real: Só aplica se redução > 15%
        if reduction > 0.15:
            return f"Optimized: {reduction:.2%} reduction"
        return "No optimization: Insufficient gain"

# Testes
def run_tests():
    # 1. Caso Comum (Grande)
    opt_large = LoopOptimizer(N=1024).optimize()
    print(f"N=1024: {opt_large}")
    assert "Optimized" in opt_large

    # 2. Caso de Borda (Pequeno)
    opt_small = LoopOptimizer(N=4).optimize()
    print(f"N=4: {opt_small}")
    assert "too small" in opt_small

    # 3. Caso Adversarial (Dependência)
    class AdversarialOptimizer(LoopOptimizer):
        def has_dependency(self, order): return True
    
    opt_adv = AdversarialOptimizer(N=1024).optimize()
    print(f"Adversarial: {opt_adv}")
    assert "Dependency violation" in opt_adv

if __name__ == "__main__":
    run_tests()