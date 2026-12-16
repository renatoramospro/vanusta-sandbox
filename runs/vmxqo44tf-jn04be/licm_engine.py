class Instruction:
    def __init__(self, name, operands, is_in_loop=True):
        self.name = name
        self.operands = operands  # Variáveis lidas
        self.is_in_loop = is_in_loop

def identify_hoistable(instructions, loop_vars):
    """
    Identifica instruções onde nenhum operando é modificado dentro do loop.
    """
    hoistable = []
    # loop_vars são variáveis modificadas dentro do loop
    for instr in instructions:
        if not any(op in loop_vars for op in instr.operands):
            hoistable.append(instr)
    return hoistable

# Exemplo: x = a + b (a, b fora do loop) vs y = x + i (i muda no loop)
instructions = [
    Instruction("t1 = a + b", ["a", "b"]),
    Instruction("t2 = t1 + i", ["t1", "i"])
]
loop_vars = ["i"]

hoisted = identify_hoistable(instructions, loop_vars)
print(f"Instruções identificadas para hoist: {[i.name for i in hoisted]}")

# Verificação de sucesso
assert len(hoisted) == 1
assert hoisted[0].name == "t1 = a + b"