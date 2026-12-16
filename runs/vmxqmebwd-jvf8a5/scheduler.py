class Instruction:
    def __init__(self, name, latency, deps=None):
        self.name = name
        self.latency = latency
        self.deps = deps or []

def simulate_pipeline(instructions):
    # Otimização: Agendamento estático (List Scheduling)
    # Movemos instruções independentes para o início para preencher latências
    ready = [i for i in instructions if not i.deps]
    waiting = [i for i in instructions if i.deps]
    
    scheduled = []
    cycle = 0
    finish_times = {}
    stalls = 0
    
    # Heurística: Prioriza independentes para evitar stalls de dependência
    queue = ready + waiting
    
    for instr in queue:
        # Verifica se as dependências foram atendidas
        if instr.deps:
            earliest_start = max([finish_times[d] for d in instr.deps])
            if earliest_start > cycle:
                stalls += (earliest_start - cycle)
                cycle = earliest_start
        
        scheduled.append(instr)
        finish_times[instr] = cycle + instr.latency
        cycle += 1
        
    return cycle, stalls

# Benchmark: Loop com dependência RAW longa
# LOAD (3 ciclos) -> ADD (depende do LOAD)
# Se não preenchermos, o ADD causa stall.
def run_experiment():
    # Cenário: LOAD (3) -> ADD (1) -> NOP (1) -> NOP (1)
    # Original: Sequencial (LOAD, ADD, NOP, NOP)
    # Otimizado: Reordenado (LOAD, NOP, NOP, ADD)
    
    def get_instrs():
        l = Instruction("LOAD", 3)
        a = Instruction("ADD", 1, deps=[l])
        n1 = Instruction("NOP1", 1)
        n2 = Instruction("NOP2", 1)
        return [l, a, n1, n2]

    # Original: [LOAD, ADD, NOP1, NOP2]
    c1, s1 = simulate_pipeline(get_instrs())
    
    # Otimizado: [LOAD, NOP1, NOP2, ADD]
    c2, s2 = simulate_pipeline([get_instrs()[0], get_instrs()[2], get_instrs()[3], get_instrs()[1]])

    print(f"Original: Ciclos={c1}, Stalls={s1}")
    print(f"Otimizado: Ciclos={c2}, Stalls={s2}")
    
    reduction = (s1 - s2) / s1 if s1 > 0 else 0
    print(f"Redução de Stalls: {reduction*100:.2f}%")
    assert reduction >= 0.15

run_experiment()