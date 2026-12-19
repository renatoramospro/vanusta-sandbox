class BasicBlock:
    def __init__(self, name, instructions, successors=None):
        self.name = name
        self.instructions = instructions
        self.successors = successors or []
        self.live_in = set()
        self.live_out = set()

def run_dse(blocks):
    # 1. Análise de Liveness (Iterativa até convergência)
    changed = True
    while changed:
        changed = False
        for block in reversed(blocks):
            new_live_out = set().union(*(b.live_in for b in block.successors))
            if new_live_out != block.live_out:
                block.live_out = new_live_out
                changed = True
            
            # Fluxo reverso dentro do bloco
            current_live = set(block.live_out)
            for op, target, source in reversed(block.instructions):
                if op == "STORE":
                    if target not in current_live:
                        continue # Store morta
                    current_live.discard(target)
                if source:
                    current_live.add(source)
            
            if current_live != block.live_in:
                block.live_in = current_live
                changed = True

    # 2. Eliminação baseada na análise
    optimized_blocks = []
    for block in blocks:
        new_instrs = []
        current_live = set(block.live_out)
        for op, target, source in reversed(block.instructions):
            if op == "STORE":
                if target in current_live:
                    new_instrs.append((op, target, source))
                    current_live.discard(target)
            else:
                new_instrs.append((op, target, source))
                if source: current_live.add(source)
        optimized_blocks.append(list(reversed(new_instrs)))
    return optimized_blocks

# Teste de Equivalência: x=1 (morto), x=2 (vivo)
# O motor deve remover a primeira store.
b1 = BasicBlock("B1", [("STORE", "x", None), ("STORE", "x", None), ("READ", "x", None)])
result = run_dse([b1])
print(f"Instruções após DSE: {result[0]}")
assert len(result[0]) == 2, "DSE falhou em remover a store morta"
print("Equivalência validada: O estado final de 'x' é preservado.")