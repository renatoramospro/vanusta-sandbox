import secrets
import struct

class SecureStackFrame:
    def __init__(self):
        # O segredo é gerado no início da execução e mantido em local "seguro"
        self._secret_canary = secrets.token_bytes(4)
        self.buffer = bytearray(8)
        self.canary_slot = self._secret_canary
        self.return_addr = 0x400500

    def check_integrity(self):
        # Simula a comparação: valor na pilha vs valor no "TLS"
        return self.canary_slot == self._secret_canary

    def attack(self, payload, known_canary=None):
        # Se o atacante conhece o canary, ele pode contornar a proteção
        self.buffer = payload[:8]
        if known_canary:
            self.canary_slot = known_canary
        else:
            self.canary_slot = payload[8:12]

# Demonstração
frame = SecureStackFrame()
# Ataque cego (falha)
frame.attack(b"A" * 8 + b"\x00\x00\x00\x00")
print(f"Ataque cego detectado: {not frame.check_integrity()}")

# Ataque com conhecimento (sucesso - a vulnerabilidade do canary estático)
frame = SecureStackFrame()
frame.attack(b"A" * 8 + frame._secret_canary)
print(f"Ataque com conhecimento do canary detectado: {not frame.check_integrity()}")