class Interval:
    def __init__(self, name, start, end):
        self.name = name
        self.start = start
        self.end = end
        self.reg = None

def linear_scan(intervals, num_regs):
    intervals.sort(key=lambda x: x.start)
    active = []
    free_regs = list(range(num_regs))
    
    for i in intervals:
        # Expira intervalos que terminaram
        active = [a for a in active if a.end > i.start]
        
        if len(active) >= num_regs:
            # Heurística: Spill o que termina mais tarde
            spill = max(active, key=lambda x: x.end)
            if spill.end > i.end:
                i.reg = spill.reg
                spill.reg = None
                active.remove(spill)
                active.append(i)
            else:
                print(f"Spill: {i.name} (Sem regs disponíveis)")
        else:
            i.reg = free_regs.pop(0)
            active.append(i)
    return intervals

# Teste de integridade
intervals = [Interval("v1", 1, 5), Interval("v2", 2, 6), Interval("v3", 3, 4)]
result = linear_scan(intervals, 2)

for r in result:
    print(f"Variável {r.name}: Registrador {r.reg}")

assert all(r.reg is not None for r in result if r.name != "v2" or r.name != "v1"), "Falha na alocação"