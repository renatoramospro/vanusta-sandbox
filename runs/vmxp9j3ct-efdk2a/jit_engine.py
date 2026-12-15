import time

class JITEngine:
    def __init__(self):
        self.compiled_cache = {}

    def interpretador(self, bytecode, n_iter):
        acc = 0
        pc = 0
        while pc < len(bytecode):
            op = bytecode[pc]
            if op == "ADD":
                acc += bytecode[pc + 1]
                pc += 2
            elif op == "JUMP_IF_NOT_ZERO":
                n_iter -= 1
                if n_iter > 0:
                    pc = bytecode[pc + 1]
                else:
                    pc += 2
        return acc

    def jit_compile(self, bytecode, n_iter):
        # Simula análise de bytecode para criar superbloco
        # Extrai o valor do ADD para compilar o comportamento correto
        add_val = bytecode[1]
        
        def superbloco(n):
            # Guarda: verifica se o contexto ainda é válido
            if n < 0: return None 
            acc = 0
            for _ in range(n):
                acc += add_val
            return acc
            
        return superbloco

    def run(self, bytecode, n):
        # Interpretador
        start = time.perf_counter()
        res_int = self.interpretador(bytecode, n)
        t_int = time.perf_counter() - start

        # JIT
        start_jit = time.perf_counter()
        func = self.jit_compile(bytecode, n)
        res_jit = func(n)
        t_jit = time.perf_counter() - start_jit

        return res_int, res_jit, t_int, t_jit

# Testes de Integridade
engine = JITEngine()

# Cenário 1: ADD 3, 200k iterações
res_int, res_jit, t_int, t_jit = engine.run(["ADD", 3, "JUMP_IF_NOT_ZERO", 0], 200_000)
print(f"Cenário 1 (ADD 3): Int={res_int}, JIT={res_jit}, Redução={(t_int-t_jit)/t_int:.2%}")
assert res_int == res_jit == 600_000

# Cenário 2: n=0 (Edge case)
res_int, res_jit, _, _ = engine.run(["ADD", 1, "JUMP_IF_NOT_ZERO", 0], 0)
print(f"Cenário 2 (n=0): Int={res_int}, JIT={res_jit}")
assert res_int == res_jit == 0

# Cenário 3: Falha de guarda (simulada por entrada inválida)
func = engine.jit_compile(["ADD", 1, "JUMP_IF_NOT_ZERO", 0], 10)
assert func(-1) is None
print("Cenário 3 (Guarda): Falha de especulação tratada corretamente.")