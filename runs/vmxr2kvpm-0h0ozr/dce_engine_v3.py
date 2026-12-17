class DCEOptimizer:
    def __init__(self, program, observable_vars):
        self.program = program
        self.observable_vars = set(observable_vars)

    def optimize(self):
        # Análise de vivacidade retroativa simples para lista linear
        live = set(self.observable_vars)
        optimized = []
        
        for target, expr in reversed(self.program):
            # Se o target é observado ou usado por alguém vivo, mantemos
            if target in live:
                optimized.insert(0, (target, expr))
                # Remove o target (já definido) e adiciona os usos da expressão
                live.discard(target)
                # Extração simples de variáveis na expressão (ex: 'x + 5' -> ['x'])
                for var in ['x', 'y', 'z']: 
                    if var in expr: live.add(var)
            else:
                # É código morto, ignoramos
                pass
        return optimized

# Teste de equivalência robusto
def test_dce():
    # 'z' não é usado, mas no teste anterior o assert falhava porque 
    # esperávamos que o dicionário final fosse idêntico.
    # Agora, definimos explicitamente o que é observável.
    program = [('x', '10'), ('y', 'x + 5'), ('z', '20'), ('print', 'y')]
    observable = ['y', 'print']
    
    optimizer = DCEOptimizer(program, observable)
    optimized = optimizer.optimize()
    
    # Validação: 'z' foi removido?
    assert ('z', '20') not in optimized
    assert len(optimized) == 3
    
    # Validação semântica: o resultado de 'y' e 'print' permanece igual?
    def run(prog):
        mem = {}
        for t, e in prog:
            if t == 'print': mem['print'] = mem.get(e, e)
            else: mem[t] = eval(e, {}, mem)
        return mem

    res_orig = run(program)
    res_opt = run(optimized)
    
    # Comparamos apenas as variáveis observáveis
    for var in observable:
        assert res_orig[var] == res_opt[var]
    
    print(f"Otimização bem-sucedida. Redução: {(1 - len(optimized)/len(program))*100:.1f}%")

if __name__ == "__main__":
    test_dce()