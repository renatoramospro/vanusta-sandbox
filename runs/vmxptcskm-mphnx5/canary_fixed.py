import secrets

class MemorySystem:
    def __init__(self, parent_canary=None):
        # O segredo é gerado apenas se não for herdado (re-seed)
        self.canary = parent_canary if parent_canary else secrets.token_bytes(4)
        self.stack = bytearray(16)
        # Inserção física do canary no buffer (índices 8 a 11)
        self.stack[8:12] = self.canary
        self.admin_flag = 0 # Índice 12

    def check_integrity(self):
        # Validação: o valor na memória ainda é o segredo?
        return self.stack[8:12] == self.canary

    def linear_overflow(self, value):
        # Estouro linear que atinge o canary
        self.stack[8] = value

    def non_linear_write(self, index, value):
        # Escrita que pula o canary
        self.stack[index] = value

    def fork_simulation(self):
        # Simula o re-seed: o filho gera seu próprio segredo
        return MemorySystem(parent_canary=secrets.token_bytes(4))

# 1. Teste de detecção de estouro linear
sys = MemorySystem()
sys.linear_overflow(0x00)
print(f"Estouro linear detectado: {not sys.check_integrity()}")

# 2. Teste de escrita não-linear (limitação)
sys2 = MemorySystem()
sys2.non_linear_write(12, 1) # Corrompe admin, pula canary
print(f"Escrita não-linear detectada (esperado False): {not sys2.check_integrity()}")

# 3. Teste de re-seed no fork
parent = MemorySystem()
child = parent.fork_simulation()
print(f"Segredo herdado (esperado False): {parent.canary == child.canary}")