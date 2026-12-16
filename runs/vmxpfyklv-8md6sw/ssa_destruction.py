class Block:
    def __init__(self, name):
        self.name = name
        self.instructions = []
        self.predecessors = []

    def add_instruction(self, instr):
        self.instructions.append(instr)

def lower_ssa_to_machine():
    # Estrutura: B1 -> B3, B2 -> B3. B3 contém x2 = phi(x0, x1)
    b1 = Block("B1")
    b1.add_instruction("MOV RAX, 10") # x0 = 10
    
    b2 = Block("B2")
    b2.add_instruction("MOV RAX, 20") # x1 = 20
    
    b3 = Block("B3")
    # SSA Destruction: O phi é removido e substituído por MOVs nos predecessores
    # Isso evita o conflito de registradores e resolve o fluxo.
    b1.add_instruction("MOV RDX, RAX") # Movendo x0 para o destino do phi
    b2.add_instruction("MOV RDX, RAX") # Movendo x1 para o destino do phi
    
    return b1.instructions, b2.instructions

b1_code, b2_code = lower_ssa_to_machine()
print(f"Código em B1 (Predecessor 1): {b1_code}")
print(f"Código em B2 (Predecessor 2): {b2_code}")