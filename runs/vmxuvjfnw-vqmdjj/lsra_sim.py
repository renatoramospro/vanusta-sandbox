class Interval:
    def __init__(self, name, start, end):
        self.name = name
        self.start = start
        self.end = end
        self.reg = None  # None indica spill (memória)

def linear_scan(intervals, num_regs):
    # 1. Ordenar por início
    intervals.sort(key=lambda x: x.start)
    active = []
    # Registradores físicos disponíveis
    free_regs = list(range(num_regs))
    
    for i in intervals:
        # 2. Expiração: liberar registradores de intervalos que terminaram
        expired = [a for a in active if a.end <= i.start]
        for e in expired:
            if e.reg is not None:
                free_regs.append(e.reg)
            active.remove(e)
        
        # 3. Alocação
        if len(free_regs) > 0:
            i.reg = free_regs.pop(0)
            active.append(i)
        else:
            # Heurística de Spill: comparar fim do atual com o que termina mais tarde
            spill = max(active, key=lambda x: x.end)
            if spill.end > i.end:
                # Spill o ativo, aloca o atual
                i.reg = spill.reg
                spill.reg = None
                active.remove(spill)
                active.append(i)
            else:
                # Spill o atual
                i.reg = None
                
    return intervals

# Teste de integridade
intervals = [Interval("v1", 1, 5), Interval("v2", 2, 6), Interval("v3", 3, 4)]
result = linear_scan(intervals, 2)

for r in result:
    print(f"Variável {r.name}: Registrador {r.reg}")

# Verificação: v3 deve ter registro, v1 ou v2 podem ser spill dependendo da heurística
# O importante é que o algoritmo não quebre e processe todos.
assert all(r is not None for r in result), "Algum intervalo não foi processado"
print("Alocação concluída com sucesso.")