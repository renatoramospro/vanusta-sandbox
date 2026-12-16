class SymbolicEngine:
    def __init__(self):
        self.paths = []

    def analyze(self, pc, cost, branch_id):
        # Simulação de ramificação: cada branch dobra o custo de análise
        # O custo real da instrução é somado ao acumulador
        if branch_id == 0:
            # Caminho A: custo 10
            self.paths.append({"pc": pc + " -> A", "cost": cost + 10})
            # Caminho B: custo 20
            self.paths.append({"pc": pc + " -> B", "cost": cost + 20})
        else:
            # Caminho C: custo 5
            self.paths.append({"pc": pc + " -> C", "cost": cost + 5})

# Demonstração do Forking
engine = SymbolicEngine()
# Estado inicial: custo 0
engine.analyze("Start", 0, 0)
engine.analyze("Start", 0, 1)

print("Caminhos explorados e seus custos:")
for p in engine.paths:
    print(f"Caminho: {p['pc']} | Custo Estimado: {p['cost']}")

# Validação do equívoco:
# O erro comum é achar que o custo é uma média. 
# A execução simbólica prova que existem caminhos distintos com custos distintos.
assert any(p['cost'] == 20 for p in engine.paths), "Falha: Caminho crítico não identificado"