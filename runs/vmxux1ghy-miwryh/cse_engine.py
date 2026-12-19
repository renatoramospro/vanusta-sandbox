class CSEOptimizer:
    def __init__(self):
        self.expr_map = {}  # 'op1 op op2' -> 'var_name'
        self.optimized_code = []

    def optimize(self, instructions):
        self.expr_map = {}
        self.optimized_code = []
        
        for instr in instructions:
            # Identifica se é atribuição simples ou operação binária
            if len(instr) == 3:  # Ex: ('a', '=', '5')
                target, op, val = instr
                # Se a variável for redefinida, invalida expressões que a usam
                self._invalidate(target)
                self.optimized_code.append(instr)
            elif len(instr) == 4:  # Ex: ('t1', 'a', '+', 'b')
                target, op1, op, op2 = instr
                expr = f"{op1} {op} {op2}"
                
                if expr in self.expr_map:
                    # Substitui por cópia: t2 = t1
                    self.optimized_code.append((target, '=', self.expr_map[expr]))
                else:
                    self._invalidate(target)
                    self.expr_map[expr] = target
                    self.optimized_code.append(instr)
        return self.optimized_code

    def _invalidate(self, var_name):
        # Remove do cache qualquer expressão que dependa da variável redefinida
        keys_to_remove = [k for k, v in self.expr_map.items() if var_name in k.split()]
        for k in keys_to_remove:
            del self.expr_map[k]

# Experimento de Verificação
instructions = [
    ('t1', 'a', '+', 'b'),
    ('t2', 'c', '*', 'd'),
    ('a', '=', '5'),        # Redefinição de 'a'
    ('t3', 'a', '+', 'b')   # Não deve ser otimizado para t1
]

optimizer = CSEOptimizer()
optimized = optimizer.optimize(instructions)

print(f"Original: {len(instructions)} instruções")
print(f"Otimizado: {len(optimized)} instruções")

# Validação: t3 não deve ser t1, pois 'a' mudou
assert optimized[3] != ('t3', '=', 't1')
print("Semântica preservada: redefinição de variável tratada corretamente.")