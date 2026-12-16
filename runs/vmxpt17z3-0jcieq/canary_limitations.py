import secrets

class MemorySystem:
    def __init__(self):
        self.canary = secrets.token_bytes(4)
        self.stack = bytearray(16) # [buf: 8][canary: 4][admin: 4]
        
    def check_integrity(self):
        return self.stack[8:12] == self.canary

    def non_linear_write(self, index, value):
        # Escrita que pula o canary (índice 12 = admin)
        self.stack[index] = value

    def fork_simulation(self):
        # Simula herança do segredo
        child = MemorySystem()
        child.canary = self.canary 
        return child

# 1. Escrita não-linear pula o canary
sys = MemorySystem()
sys.non_linear_write(12, 1) # Corrompe admin sem tocar no canary
print(f"Escrita não-linear detectada: {not sys.check_integrity()}")

# 2. Herança no fork
parent = MemorySystem()
child = parent.fork_simulation()
print(f"Segredo herdado (vulnerável): {parent.canary == child.canary}")