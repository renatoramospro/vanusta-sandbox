class Block:
    def __init__(self, name, use, defs):
        self.name = name
        self.use = set(use)
        self.defs = set(defs)
        self.succs = []
        self.live_in = set()
        self.live_out = set()

    def __repr__(self):
        return f"Block({self.name}, In={self.live_in}, Out={self.live_out})"

def run_liveness(blocks):
    # Algoritmo de ponto fixo para Liveness Analysis
    changed = True
    while changed:
        changed = False
        # Em análise backward, a ordem de processamento dos blocos 
        # não altera o resultado final, apenas a velocidade de convergência.
        for b in blocks:
            # LiveOut = União dos LiveIn dos sucessores
            new_out = set().union(*(s.live_in for s in b.succs))
            b.live_out = new_out
            
            # LiveIn = Use U (LiveOut - Defs)
            new_in = b.use.union(b.live_out - b.defs)
            
            if new_in != b.live_in:
                b.live_in = new_in
                changed = True

# Grafo: B1 (uses b, defs a) -> B2 (uses a) -> B1
b1 = Block("B1", ["b"], ["a"])
b2 = Block("B2", ["a"], [])
b1.succs = [b2]
b2.succs = [b1]

run_liveness([b1, b2])

print(f"B1 LiveIn: {b1.live_in}")
print(f"B2 LiveIn: {b2.live_in}")

# Validação:
# Em B2, 'a' é usada, logo 'a' está em B2.live_in.
# Em B1, 'a' é definida, logo 'a' é removida do LiveOut (que contém 'a' vindo de B2).
# Portanto, 'a' NÃO deve estar em B1.live_in (a menos que venha de outro lugar).
assert 'b' in b1.live_in
assert 'a' not in b1.live_in
assert 'a' in b2.live_in
print("Análise de Liveness validada com sucesso.")