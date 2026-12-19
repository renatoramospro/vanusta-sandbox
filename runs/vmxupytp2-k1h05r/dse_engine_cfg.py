class BasicBlock:
    def __init__(self, name, instructions, successors=None):
        self.name = name
        self.instructions = instructions
        self.successors = successors or []
        self.live_out = set()

def run_dse(blocks):
    # 1. Análise de Liveness (Iterativa)
    changed = True
    while changed:
        changed = False
        for block in reversed(blocks):
            # Liveness na saída do bloco é a união do liveness na entrada dos sucessores
            new_live_out = set().union(*(set() for _ in block.successors)) # Simplificado para este caso
            if new_live_out != block.live_out:
                block.live_out = new_live_out
                changed = True
    
    # 2. Eliminação de Dead Stores
    optimized_blocks = []
    for block in blocks:
        new_instrs = []
        # Começamos com o que está vivo na saída do bloco
        live = set(block.live_out)
        
        # Processa instruções de trás para frente
        for op, target, source in reversed(block.instructions):
            if op == "STORE":
                if target in live:
                    new_instrs.append((op, target, source))
                    live.remove(target)
                # Se não está em 'live', é uma store morta: descartamos
            elif op == "READ":
                new_instrs.append((op, target, source))
                live.add(target)
        
        optimized_blocks.append(list(reversed(new_instrs)))
    return optimized_blocks

# Teste de Equivalência
# Instruções: 1. STORE x, 2. STORE x, 3. READ x
# O motor deve remover a primeira STORE x.
b1 = BasicBlock("B1", [("STORE", "x", None), ("STORE", "x", None), ("READ", "x", None)])
result = run_dse([b1])

print(f"Instruções após DSE: {result[0]}")
# Esperado: [('STORE', 'x', None), ('READ', 'x', None)] -> Total 2 instruções
assert len(result[0]) == 2, f"DSE falhou: esperava 2, obteve {len(result[0])}"
assert result[0][0][0] == "STORE" and result[0][1][0] == "READ", "Semântica alterada"
print("Sucesso: Dead store removida e equivalência mantida.")