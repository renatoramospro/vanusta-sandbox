import time

# Bytecode: (OPCODE, ARG)
# 0: HALT, 1: JUMP_IF_TRUE, 2: INC_COUNTER, 3: JUMP_TO_START
# O programa simula um loop que executa 10 vezes e depois sai.
# O branch condicional (OP 1) ocorre no final do loop.
program = [
    (2, 0), # 0: Inc
    (1, 0), # 1: Branch se True (volta para 0)
    (0, 0)  # 2: Halt
]

class VM:
    def __init__(self, use_predictor=False):
        self.pc = 0
        self.use_predictor = use_predictor
        self.predictor = [2] * 10 # Tabela de 2-bits
        self.miss_penalty = 5     # Penalidade de 5 ciclos por erro
        self.cycles = 0

    def run(self, iterations):
        self.pc = 0
        self.cycles = 0
        loop_count = 0
        
        while self.pc < len(program):
            op, arg = program[self.pc]
            if op == 0: break
            
            if op == 1: # Branch condicional
                # O loop deve rodar 'iterations' vezes
                actual = (loop_count < iterations - 1)
                
                # Predição
                state = self.predictor[self.pc]
                prediction = (state >= 2) if self.use_predictor else False
                
                # Penalidade
                if prediction != actual:
                    self.cycles += self.miss_penalty
                
                # Atualização do preditor
                if self.use_predictor:
                    if actual: self.predictor[self.pc] = min(3, state + 1)
                    else: self.predictor[self.pc] = max(0, state - 1)
                
                self.pc = 0 if actual else self.pc + 1
                if actual: loop_count += 1
            else:
                self.pc += 1
                self.cycles += 1 # Custo de instrução normal

# Benchmark
iters = 10000
vm_no_pred = VM(use_predictor=False)
vm_pred = VM(use_predictor=True)

# Execução
vm_no_pred.run(iters)
vm_pred.run(iters)

print(f"Ciclos Sem Predição: {vm_no_pred.cycles}")
print(f"Ciclos Com Predição: {vm_pred.cycles}")
melhoria = ((vm_no_pred.cycles - vm_pred.cycles) / vm_no_pred.cycles) * 100
print(f"Melhoria: {melhoria:.2f}%")
assert melhoria > 15, "A melhoria deve ser superior a 15%"