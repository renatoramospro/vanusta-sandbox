import time
import random

# Simulação de Bytecode: [OPCODE, ARG]
# OP_JUMP_IF_TRUE: 1, OP_INC: 2, OP_HALT: 0
program = [(2, 1), (1, 5), (2, 1), (2, 1), (2, 1), (0, 0)]

class VM:
    def __init__(self, use_predictor=False):
        self.pc = 0
        self.use_predictor = use_predictor
        self.predictor = [2] * 10  # Tabela de 2-bits (2 = Weakly Taken)
        self.hits = 0
        self.misses = 0

    def run(self, data_pattern):
        self.pc = 0
        self.hits = 0
        self.misses = 0
        idx = 0
        while self.pc < len(program):
            op, arg = program[self.pc]
            if op == 0: break
            if op == 1: # Branch
                actual = data_pattern[idx % len(data_pattern)]
                idx += 1
                
                prediction = False
                if self.use_predictor:
                    state = self.predictor[self.pc]
                    prediction = state >= 2
                    # Atualiza preditor
                    if actual:
                        self.predictor[self.pc] = min(3, state + 1)
                    else:
                        self.predictor[self.pc] = max(0, state - 1)
                
                if prediction == actual: self.hits += 1
                else: self.misses += 1
                
                self.pc = arg if actual else self.pc + 1
            else:
                self.pc += 1

# Benchmark
pattern = [random.choice([True, False]) for _ in range(10000)]
vm_no_pred = VM(use_predictor=False)
vm_pred = VM(use_predictor=True)

start = time.perf_counter()
for _ in range(100): vm_no_pred.run(pattern)
t_no_pred = time.perf_counter() - start

start = time.perf_counter()
for _ in range(100): vm_pred.run(pattern)
t_pred = time.perf_counter() - start

print(f"Tempo Sem Predição: {t_no_pred:.4f}s")
print(f"Tempo Com Predição: {t_pred:.4f}s")
print(f"Melhoria: {((t_no_pred - t_pred)/t_no_pred)*100:.2f}%")