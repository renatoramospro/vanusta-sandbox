class CSEOptimizer:
    def __init__(self):
        self.expr_map = {}  # Mapeia 'op1 op op2' -> 'temp_var'
        self.optimized_code = []

    def optimize(self, instructions):
        for target, op1, op, op2 in instructions:
            expr = f"{op1} {op} {op2}"
            
            # Se a expressão já foi calculada, substitui por uma cópia
            if expr in self.expr_map:
                self.optimized_code.append((target, '=', self.expr_map[expr]))
            else:
                # Caso contrário, registra a expressão e mantém a instrução
                self.expr_map[expr] = target
                self.optimized_code.append((target, op1, op, op2))
        return self.optimized_code

# Teste de Benchmark
code = [
    ('t1', 'a', '+', 'b'),
    ('t2', 'c', '*', 'd'),
    ('t3', 'a', '+', 'b'), # Redundante
]

optimizer = CSEOptimizer()
optimized = optimizer.optimize(code)

print("Código Original:", code)
print("Código Otimizado:", optimized)

# Verificação de sucesso
assert len(optimized) == 3
assert optimized[2] == ('t3', '=', 't1')
print("Sucesso: Redundância eliminada.")