class Block:
    def __init__(self, name, use, defs):
        self.name = name
        self.use = set(use)
        self.defs = set(defs)
        self.succs = []
        self.live_in = set()
        self.live_out = set()

def get_rpo(blocks):
    """Gera a Reverse Post-Order para garantir convergência eficiente."""
    visited = set()
    order = []

    def dfs(b):
        visited.add(b)
        for s in b.succs:
            if s not in visited:
                dfs(s)
        order.append(b)

    # Inicia DFS a partir dos blocos de entrada
    for b in blocks:
        if b not in visited:
            dfs(b)
    return order[::-1] # Retorna RPO

def run_liveness_fixed(blocks):
    # A ordem de processamento para análise backward deve ser RPO
    # para minimizar o número de iterações até o ponto fixo.
    order = get_rpo(blocks)
    
    changed = True
    while changed:
        changed = False
        # Iteramos na ordem inversa da RPO (ou seja, processando sucessores primeiro)
        for b in reversed(order):
            new_out = set().union(*(s.live_in for s in b.succs))
            b.live_out = new_out
            
            new_in = b.use.union(b.live_out - b.defs)
            
            if new_in != b.live_in:
                b.live_in = new_in
                changed = True

# Teste: Grafo com ciclo (B1 -> B2 -> B1)
b1 = Block("B1", ["b"], ["a"])
b2 = Block("B2", ["a"], [])
b1.succs = [b2]
b2.succs = [b1]

run_liveness_fixed([b1, b2])

print(f"B1 LiveIn: {b1.live_in}")
print(f"B2 LiveIn: {b2.live_in}")

# Validação: Em um loop, 'a' e 'b' devem estar vivos em ambos
assert 'a' in b1.live_in and 'b' in b1.live_in
assert 'a' in b2.live_in and 'b' in b2.live_in
print("Análise com ordenação topológica concluída com sucesso.")