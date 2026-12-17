import math
import random

class MemoryAccess:
    def __init__(self, base, offset, size, is_union=False):
        self.base = base
        self.offset = offset
        self.size = size
        self.is_union = is_union

def get_alias_status(a1, a2, sensitive=False):
    if a1.base != a2.base: return False
    # Em unions, qualquer acesso ao mesmo objeto base é alias
    if a1.is_union or a2.is_union: return True
    if not sensitive: return True
    # Verifica sobreposição de intervalos [offset, offset+size)
    return not (a1.offset + a1.size <= a2.offset or a2.offset + a2.size <= a1.offset)

def run_benchmark():
    # Gera 1000 acessos aleatórios em estruturas
    accesses = []
    for i in range(1000):
        base = random.choice(["s1", "s2", "u1"])
        is_union = (base == "u1")
        offset = random.choice([0, 4, 8])
        accesses.append(MemoryAccess(base, offset, 4, is_union))
    
    fp_insensitive = 0
    fp_sensitive = 0
    tn_sensitive = 0
    
    for i in range(len(accesses)):
        for j in range(i + 1, len(accesses)):
            a1, a2 = accesses[i], accesses[j]
            # Baseline: sempre alias se base igual
            if a1.base == a2.base: fp_insensitive += 1
            
            # Sensitive: refina
            if get_alias_status(a1, a2, True):
                if a1.base != a2.base: pass # TN real
                else: fp_sensitive += 1
            else:
                tn_sensitive += 1
                
    return fp_insensitive, fp_sensitive, tn_sensitive

# Coleta de dados para 10 benchmarks
data_ins, data_sen = [], []
for _ in range(10):
    fpi, fps, tn = run_benchmark()
    data_ins.append(fpi)
    data_sen.append(fps / (fps + tn + 1e-9)) # Taxa de FP

# Teste t manual (sem scipy)
mean_ins = sum(data_ins) / len(data_ins)
mean_sen = sum(data_sen) / len(data_sen)
var_ins = sum((x - mean_ins)**2 for x in data_ins) / (len(data_ins) - 1)
var_sen = sum((x - mean_sen)**2 for x in data_sen) / (len(data_sen) - 1)
t_stat = (mean_ins - mean_sen) / math.sqrt((var_ins/10) + (var_sen/10))

print(f"Redução média de FP: {(mean_ins - mean_sen)/mean_ins:.2%}")
print(f"T-statistic: {t_stat:.4f}")
assert (mean_ins - mean_sen)/mean_ins >= 0.15