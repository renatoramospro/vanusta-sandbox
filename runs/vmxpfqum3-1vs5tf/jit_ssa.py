class SSAInstruction:
    def __init__(self, target, op, args):
        self.target = target
        self.op = op
        self.args = args

# Simulação de um bloco básico com SSA
# x0 = 10
# x1 = 20
# x2 = phi(x0, x1)
ssa_code = [
    SSAInstruction('x0', 'const', [10]),
    SSAInstruction('x1', 'const', [20]),
    SSAInstruction('x2', 'phi', ['x0', 'x1'])
]

def lower_ssa_to_machine(instructions):
    """
    Simula a descida de SSA para código linear.
    O erro comum é ignorar que phi depende do caminho de execução.
    """
    machine_code = []
    for instr in instructions:
        if instr.op == 'phi':
            # Em um JIT real, aqui inseriríamos 'mov' nos blocos predecessores
            machine_code.append(f"// Mapeando PHI para {instr.target}: requer inserção de MOVE nos blocos de origem")
        else:
            machine_code.append(f"MOV {instr.target}, {instr.args[0]}")
    return machine_code

print("Resultado da tradução SSA:")
for line in lower_ssa_to_machine(ssa_code):
    print(line)