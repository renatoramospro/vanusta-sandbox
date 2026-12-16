import time

class DeoptException(Exception):
    def __init__(self, pc, state):
        self.pc = pc
        self.state = state

# Simulador de VM
class VM:
    def __init__(self):
        self.pc = 0
        self.locals = [0] * 10
        # Deopt Table: mapeia PC otimizado -> (PC bytecode, mapeamento de registradores)
        self.deopt_table = {
            0xAA: {"bytecode_pc": 5, "map": {"r1": 0, "r2": 1}}
        }

    def execute_optimized(self, x, y):
        # Simulação de código JIT: r1=x, r2=y
        r1, r2 = x, y
        # Guard: assume que x é int
        if not isinstance(r1, int):
            raise DeoptException(0xAA, {"r1": r1, "r2": r2})
        return r1 + r2

    def deoptimize(self, exc):
        mapping = self.deopt_table[exc.pc]
        self.pc = mapping["bytecode_pc"]
        for reg, slot in mapping["map"].items():
            self.locals[slot] = exc.state[reg]
        print(f"Deotimização concluída. PC: {self.pc}, Locals: {self.locals}")

# Teste
vm = VM()
try:
    start = time.perf_counter()
    vm.execute_optimized("string_invalida", 10)
except DeoptException as e:
    vm.deoptimize(e)
    end = time.perf_counter()
    print(f"Tempo de desotimização: {(end - start) * 1000:.4f} ms")
    assert vm.locals[0] == "string_invalida"