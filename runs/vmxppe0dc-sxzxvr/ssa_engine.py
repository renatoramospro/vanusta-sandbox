class Instruction:
    def __init__(self, target, args, op="assign"):
        self.target = target
        self.args = args
        self.op = op

class BasicBlock:
    def __init__(self, name):
        self.name = name
        self.instructions = []

def validate_ssa(blocks):
    """Verifica se cada variável é definida apenas uma vez."""
    definitions = {}
    for block in blocks:
        for inst in block.instructions:
            if inst.target in definitions:
                raise ValueError(f"Violação SSA: {inst.target} redefinido em {block.name}")
            definitions[inst.target] = block.name
    return True

# Cenário: Conversão de um if-else simples
# x = 1; if (...) { y = x + 1 } else { y = x + 2 }; z = phi(y1, y2)
b1 = BasicBlock("entry")
b1.instructions.append(Instruction("x1", [1]))

b2 = BasicBlock("then")
b2.instructions.append(Instruction("y1", ["x1", 1], "add"))

b3 = BasicBlock("else")
b3.instructions.append(Instruction("y2", ["x1", 2], "add"))

b4 = BasicBlock("exit")
b4.instructions.append(Instruction("y3", ["y1", "y2"], "phi"))

# Teste 1: SSA Válido
try:
    validate_ssa([b1, b2, b3, b4])
    print("Teste 1: SSA Válido - OK")
except ValueError as e:
    print(f"Teste 1: Falhou - {e}")

# Teste 2: Contraexemplo (Violação de definição única)
b_bad = BasicBlock("bad")
b_bad.instructions.append(Instruction("x1", [10])) # x1 já foi definido em b1
try:
    validate_ssa([b1, b_bad])
except ValueError as e:
    print(f"Teste 2: Contraexemplo capturado - {e}")