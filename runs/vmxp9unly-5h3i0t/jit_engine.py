import time

class JITEngine:
    def __init__(self):
        self.compiled_cache = {}

    def interpretador(self, bytecode, n_iter):
        acc = 0
        pc = 0
        # Semântica: loop só executa se n_iter > 0
        while n_iter > 0:
            pc = 0
            while pc < len(bytecode):
                op = bytecode[pc]
                if op == "ADD":
                    acc += bytecode[pc + 1]
                    pc += 2
                elif op == "JUMP_IF_NOT_ZERO":
                    n_iter -= 1
                    pc = bytecode[pc + 1]
                else:
                    pc += 1
        return acc

    def jit_compile(self, bytecode, n_iter):
        # Extrai lógica do superbloco (ADDs)
        ops = []
        pc = 0
        while pc < len(bytecode):
            if bytecode[pc] == "ADD":
                ops.append(bytecode[pc+1])
                pc += 2
            else: pc += 1

        def superbloco(n):
            # Guarda: se n for inválido, fallback para interpretador
            if n <= 0: return self.interpretador(bytecode, n)
            acc = 0
            for _ in range(n):
                for val in ops:
                    acc += val
            return acc
        return superbloco

    def run(self, bytecode, n):
        res_int = self.interpretador(bytecode, n)
        func = self.jit_compile(bytecode, n)
        res_jit = func(n)
        return res_int, res_jit

# Testes de Integridade
engine = JITEngine()

# 1. Caso n=0 (Corrigido)
res_int, res_jit = engine.run(["ADD", 1, "JUMP_IF_NOT_ZERO", 0], 0)
print(f"Cenário n=0: Int={res_int}, JIT={res_jit}")
assert res_int == res_jit == 0

# 2. Caso ADD 3 (Caminho feliz)
res_int, res_jit = engine.run(["ADD", 3, "JUMP_IF_NOT_ZERO", 0], 100)
print(f"Cenário ADD 3: Int={res_int}, JIT={res_jit}")
assert res_int == res_jit == 300

# 3. Caso Múltiplos ADDs (Integridade de superbloco)
bc = ["ADD", 1, "ADD", 2, "JUMP_IF_NOT_ZERO", 0]
res_int, res_jit = engine.run(bc, 100)
print(f"Cenário Multi-ADD: Int={res_int}, JIT={res_jit}")
assert res_int == res_jit == 300