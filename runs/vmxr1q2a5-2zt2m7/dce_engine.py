class Instruction:
    def __init__(self, id, target, deps, side_effect=False):
        self.id = id
        self.target = target
        self.deps = deps  # Variáveis das quais esta instrução depende
        self.side_effect = side_effect
        self.is_live = False

def run_dce(instructions):
    # 1. Identificar instruções "vivas" (aquelas com side-effects ou que são usadas)
    # O estado final é o que importa.
    live_vars = set()
    # Assume que a última instrução ou side-effects são necessários
    worklist = [i for i in instructions if i.side_effect]
    
    # Adiciona dependências recursivamente
    processed = set()
    while worklist:
        instr = worklist.pop()
        if instr.id not in processed:
            instr.is_live = True
            processed.add(instr.id)
            # Adiciona instruções que definem as variáveis que esta usa
            for dep in instr.deps:
                for cand in instructions:
                    if cand.target == dep:
                        worklist.append(cand)
    
    return [i for i in instructions if i.is_live]

# Benchmark: Cálculo redundante
# x = 10; y = 20; z = x + y; print(x)
program = [
    Instruction(1, 'x', []),           # x = 10
    Instruction(2, 'y', []),           # y = 20
    Instruction(3, 'z', ['x', 'y']),   # z = x + y (Redundante)
    Instruction(4, None, ['x'], True)  # print(x) (Side effect)
]

optimized = run_dce(program)
print(f"Instruções originais: {len(program)}")
print(f"Instruções otimizadas: {len(optimized)}")
assert len(optimized) == 2, "DCE falhou em remover z e y"