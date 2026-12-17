class Block:
    def __init__(self, name, instructions, successors=None):
        self.name = name
        self.instructions = instructions # Lista de (target, uses)
        self.successors = successors or []
        self.live_out = set()

def compute_liveness(blocks):
    changed = True
    while changed:
        changed = False
        for b in reversed(blocks):
            # OUT[B] = União dos IN[S] de todos os sucessores
            new_out = set().union(*(s.live_out for s in b.successors))
            
            # IN[B] = USE[B] U (OUT[B] - DEF[B])
            new_in = set()
            for target, uses in reversed(b.instructions):
                new_in.update(uses)
                if target: new_in.discard(target)
            new_in.update(new_out)
            
            if new_in != b.live_out:
                b.live_out = new_in
                changed = True
    return blocks

# Benchmark: if (cond) { x = 10 } else { x = 20 }; print(x)
# O motor deve manter as atribuições pois 'x' é usado no print final.
b_if = Block("if", [('x', [])])
b_else = Block("else", [('x', [])])
b_exit = Block("exit", [(None, ['x'])], []) # print(x)
b_if.successors = [b_exit]
b_else.successors = [b_exit]
b_start = Block("start", [('cond', [])], [b_if, b_else])

blocks = [b_start, b_if, b_else, b_exit]
compute_liveness(blocks)

# Validação: 'x' deve estar vivo na saída dos blocos if/else
print(f"x vivo após if: {'x' in b_if.live_out}")
assert 'x' in b_if.live_out, "Erro: x deveria estar vivo no bloco if"