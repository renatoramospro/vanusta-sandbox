class Instruction:
    def __init__(self, name, latency, deps=None):
        self.name = name
        self.latency = latency
        self.deps = deps or []

def schedule(instructions):
    # Simulação simplificada de List Scheduling
    ready = [i for i in instructions if not i.deps]
    scheduled = []
    time = 0
    
    while ready:
        # Heurística: escolher a instrução com maior latência (Critical Path)
        instr = max(ready, key=lambda x: x.latency)
        scheduled.append(instr)
        ready.remove(instr)
        time += instr.latency
        
        # Atualiza dependências
        for i in instructions:
            if instr in i.deps:
                i.deps.remove(instr)
                if not i.deps:
                    ready.append(i)
    return scheduled

# Cenário: LOAD (latência 2) -> ADD (depende do LOAD) -> NOP (independente)
# Sem agendamento: LOAD, ADD (stall), NOP
# Com agendamento: LOAD, NOP, ADD (sem stall)

instrs = [
    Instruction("LOAD", 2),
    Instruction("ADD", 1),
    Instruction("NOP", 1)
]
# Definir dependência: ADD depende de LOAD
instrs[1].deps = [instrs[0]]

print("Ordem original: LOAD, ADD, NOP")
print("Ordem otimizada pelo motor:")
for i in schedule(instrs):
    print(f" -> {i.name}")