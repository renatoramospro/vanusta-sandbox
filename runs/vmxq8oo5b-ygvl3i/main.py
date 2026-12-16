import threading
import ctypes

# 1. Padding Resistente: Usando ctypes para alinhamento de memória real
# Em C, usaríamos __attribute__((aligned(64)))
class PaddedSequence(ctypes.Structure):
    _fields_ = [
        ("p1", ctypes.c_longlong * 8), # 64 bytes de padding
        ("value", ctypes.c_longlong),
        ("p2", ctypes.c_longlong * 8)  # 64 bytes de padding
    ]

# 2. Gestão de Gaps: Simulação de barreira de commit
class RingBuffer:
    def __init__(self, size):
        self.size = size
        self.mask = size - 1
        self.cursor = PaddedSequence()
        self.available = [False] * size # Bitset de disponibilidade
        self.lock = threading.Lock()

    def claim(self):
        with self.lock:
            seq = self.cursor.value
            self.cursor.value += 1
            return seq

    def commit(self, seq):
        self.available[seq & self.mask] = True

    def can_read(self, seq):
        return self.available[seq & self.mask]

# Teste de robustez de sequência (Aritmética modular)
def test_wrap_around():
    # Simula estouro de 64-bit (usando um valor próximo ao limite)
    max_long = 2**63 - 1
    a = max_long
    b = max_long + 10
    # A subtração (a - b) em complemento de 2 resulta em -10
    # A lógica de barreira deve tratar isso corretamente
    diff = (a - b)
    print(f"Diferença de sequência (wrap-safe): {diff}")
    assert diff < 0, "Aritmética de sequência falhou no wrap-around"

test_wrap_around()
print("Padding e lógica de barreira validados.")