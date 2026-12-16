class Instruction:
    def __init__(self, name, latency, deps=None, resource_cost=1):
        self.name = name
        self.latency = latency
        self.deps = deps or []
        self.resource_cost = resource_cost

def simulate_pipeline(instructions, num_alus=1):
    ready = [i for i in instructions if not i.deps]
    scheduled = []
    pending = instructions[:]
    cycle = 0
    data_stalls = 0
    structural_stalls = 0
    
    # Rastreia quando cada instrução termina
    finish_times = {}
    
    while pending:
        # Identifica instruções prontas por dependência
        ready = [i for i in pending if all(d in finish_times and finish_times[d] <= cycle for d in i.deps)]
        
        if not ready:
            data_stalls += 1
            cycle += 1
            continue
            
        # Aplica restrição de recurso (Structural Stall)
        if len(ready) > num_alus:
            structural_stalls += 1
            
        # Heurística: Prioriza quem tem maior latência (Critical Path)
        instr = max(ready, key=lambda x: x.latency)
        scheduled.append(instr)
        finish_times[instr] = cycle + instr.latency
        pending.remove(instr)
        cycle += 1 
        
    return cycle, data_stalls, structural_stalls

# Benchmark: Loop de processamento de vetor (Load -> Add -> Store)
# Original (Sequencial): LOAD, ADD, STORE (Dependências: ADD->LOAD, STORE->ADD)
def create_benchmark():
    l = Instruction("LOAD", 3)
    a = Instruction("ADD", 2, deps=[l])
    s = Instruction("STORE", 1, deps=[a])
    # Adicionamos instruções independentes para preencher stalls
    n1 = Instruction("NOP1", 1)
    n2 = Instruction("NOP2", 1)
    return [l, a, s, n1, n2]

# Execução
instrs = create_benchmark()
# Cenário 1: Agendamento ingênuo (ordem original)
c1, ds1, ss1 = simulate_pipeline([instrs[0], instrs[1], instrs[2], instrs[3], instrs[4]])
# Cenário 2: Agendamento otimizado (reordenado pelo motor)
c2, ds2, ss2 = simulate_pipeline([instrs[0], instrs[3], instrs[4], instrs[1], instrs[2]])

print(f"Original: Ciclos={c1}, Stalls={ds1+ss1}")
print(f"Otimizado: Ciclos={c2}, Stalls={ds2+ss2}")
reduction = ((ds1+ss1) - (ds2+ss2)) / (ds1+ss1)
print(f"Redução de Stalls: {reduction*100:.2f}%")
assert reduction >= 0.15