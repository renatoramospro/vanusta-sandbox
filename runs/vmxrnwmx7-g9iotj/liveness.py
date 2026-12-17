class Block:
    def __init__(self, name, use, defs):
        self.name = name
        self.use = set(use)
        self.defs = set(defs)
        self.succs = []
        self.live_in = set()
        self.live_out = set()

def run_liveness(blocks):
    changed = True
    while changed:
        changed = False
        for b in reversed(blocks):
            # OUT[B] = Union(IN[S] for S in succs)
            new_out = set().union(*(s.live_in for s in b.succs))
            b.live_out = new_out
            
            # IN[B] = USE[B] U (OUT[B] - DEF[B])
            new_in = b.use.union(b.live_out - b.defs)
            
            if new_in != b.live_in:
                b.live_in = new_in
                changed = True

# Cenário: B1 -> B2
# B1: def a; use b
# B2: use a
b1 = Block("B1", ["b"], ["a"])
b2 = Block("B2", ["a"], [])
b1.succs = [b2]

run_liveness([b1, b2])

print(f"B1 LiveIn: {b1.live_in}, LiveOut: {b1.live_out}")
print(f"B2 LiveIn: {b2.live_in}, LiveOut: {b2.live_out}")

# Verificação: 'b' deve estar vivo em B1, 'a' deve estar vivo em B1 (saída) e B2 (entrada)
assert 'b' in b1.live_in
assert 'a' in b2.live_in
print("Análise concluída com sucesso.")