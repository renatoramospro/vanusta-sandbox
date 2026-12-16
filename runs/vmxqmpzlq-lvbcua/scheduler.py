class Instruction:
    def __init__(self, id, name, latency, deps=None):
        self.id = id
        self.name = name
        self.latency = latency
        self.deps = deps or []

    def __repr__(self):
        return f"{self.name}({self.id})"

def simulate_pipeline(instructions):
    # Otimização: List Scheduling
    # O motor processa instruções garantindo que dependências estejam no dicionário
    scheduled = []
    finish_times = {}
    cycle = 0
    stalls = 0
    
    # Lista de trabalho: processamos na ordem fornecida pelo agendador
    for instr in instructions:
        # Calcula quando a instrução pode começar (após todas as dependências terminarem)
        start_time = 0
        for dep in instr.deps:
            if dep.id in finish_times:
                start_time = max(start_time, finish_times[dep.id])
            else:
                # Se a dependência não foi agendada, erro de lógica no agendador
                raise ValueError(f"Dependência {dep.id} não processada antes de {instr.id}")
        
        # Se o ciclo atual é menor que o tempo de início, temos um stall
        if cycle < start_time:
            stalls += (start_time - cycle)
            cycle = start_time
            
        scheduled.append(instr)
        finish_times[instr.id] = cycle + instr.latency
        cycle += 1
        
    return cycle, stalls

def run_experiment():
    # Cenário: LOAD (3) -> ADD (1) | NOP1 (1) | NOP2 (1)
    # A dependência é: ADD depende do LOAD.
    # Original: [LOAD, ADD, NOP1, NOP2]
    # Otimizado: [LOAD, NOP1, NOP2, ADD]
    
    def get_instrs():
        l = Instruction(1, "LOAD", 3)
        a = Instruction(2, "ADD", 1, deps=[l])
        n1 = Instruction(3, "NOP1", 1)
        n2 = Instruction(4, "NOP2", 1)
        return [l, a, n1, n2]

    # Original
    c1, s1 = simulate_pipeline(get_instrs())
    
    # Otimizado: Reordenado manualmente para preencher o stall
    instrs = get_instrs()
    # Ordem: LOAD(1), NOP1(3), NOP2(4), ADD(2)
    optimized_order = [instrs[0], instrs[2], instrs[3], instrs[1]]
    c2, s2 = simulate_pipeline(optimized_order)

    print(f"Original: Ciclos={c1}, Stalls={s1}")
    print(f"Otimizado: Ciclos={c2}, Stalls={s2}")
    
    reduction = (s1 - s2) / s1 if s1 > 0 else 0
    print(f"Redução de Stalls: {reduction*100:.2f}%")
    assert reduction >= 0.15

if __name__ == "__main__":
    run_experiment()