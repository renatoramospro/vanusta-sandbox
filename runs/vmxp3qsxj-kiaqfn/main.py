class GSharePredictor:
    def __init__(self, history_bits=10):
        self.history_bits = history_bits
        self.ghr = 0
        self.table = [2] * (1 << history_bits) # Tabela de 2-bits

    def _get_index(self, pc):
        return (pc ^ self.ghr) & ((1 << self.history_bits) - 1)

    def predict(self, pc):
        return self.table[self._get_index(pc)] >= 2

    def update(self, pc, actual):
        idx = self._get_index(pc)
        state = self.table[idx]
        if actual: self.table[idx] = min(3, state + 1)
        else: self.table[idx] = max(0, state - 1)
        self.ghr = ((self.ghr << 1) | int(actual)) & ((1 << self.history_bits) - 1)

def run_benchmark(pattern, use_gshare=False):
    # Simula 10.000 branches seguindo um padrão específico
    predictor = GSharePredictor()
    cycles = 0
    miss_penalty = 5
    
    for i, actual in enumerate(pattern):
        pc = i % 10 # Simula branches em diferentes endereços
        if use_gshare:
            pred = predictor.predict(pc)
            if pred != actual: cycles += miss_penalty
            predictor.update(pc, actual)
        else:
            # Baseline: Estático Not-Taken
            if actual: cycles += miss_penalty
        cycles += 1 # Instrução base
    return cycles

# Cenário: Padrão correlacionado (T, T, NT, T, T, NT...)
# O preditor por PC falharia aqui, o GShare aprende a correlação.
pattern = ([True, True, False] * 3333)
cycles_baseline = run_benchmark(pattern, use_gshare=False)
cycles_gshare = run_benchmark(pattern, use_gshare=True)

melhoria = ((cycles_baseline - cycles_gshare) / cycles_baseline) * 100
print(f"Baseline (Estático): {cycles_baseline} ciclos")
print(f"GShare: {cycles_gshare} ciclos")
print(f"Melhoria em padrão correlacionado: {melhoria:.2f}%")

assert melhoria > 15, "GShare deve superar 15% em padrões correlacionados"