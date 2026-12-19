class DSEEngine:
    def __init__(self, instructions):
        self.instructions = instructions

    def run(self):
        # Mapeia variáveis vivas no final do bloco
        live_out = set()
        to_remove = []
        
        # Análise de fluxo reverso
        for i in reversed(range(len(self.instructions))):
            op, target, source = self.instructions[i]
            
            if op == "STORE":
                if target not in live_out:
                    to_remove.append(i)
                else:
                    live_out.discard(target)
            
            if source:
                live_out.add(source)
                
        return to_remove

# Programa: x=1 (morto), y=2 (vivo), x=3 (vivo)
program = [
    ("STORE", "x", None), # Morta: x é sobrescrito antes de ser lido
    ("STORE", "y", None), # Viva: y é lido depois
    ("STORE", "x", None), # Viva: x é lido depois
    ("READ",  "y", None),
    ("READ",  "x", None)
]

engine = DSEEngine(program)
dead_indices = engine.run()

print(f"Instruções mortas nos índices: {dead_indices}")
assert 0 in dead_indices, "Falha: Deveria ter identificado o índice 0 como morto"
print("Resultado: DSE identificou corretamente a store morta.")