import threading
import ctypes

class PaddedSequence(ctypes.Structure):
    _fields_ = [
        ("p1", ctypes.c_longlong * 8),
        ("value", ctypes.c_longlong),
        ("p2", ctypes.c_longlong * 8)
    ]

class RingBuffer:
    def __init__(self, size):
        self.size = size
        self.mask = size - 1
        self.cursor = PaddedSequence()
        # Armazena a sequência completa para evitar dirty reads entre voltas
        self.available = [-1] * size 
        self.lock = threading.Lock()

    def claim(self):
        with self.lock:
            seq = self.cursor.value
            self.cursor.value += 1
            return seq

    def commit(self, seq):
        # Marca o slot com a sequência atual
        self.available[seq & self.mask] = seq

    def can_read(self, seq):
        # Só é legível se o valor no array for exatamente a sequência esperada
        return self.available[seq & self.mask] == seq

def test_wrap_around_and_dirty_read():
    rb = RingBuffer(4) # Buffer pequeno para forçar wrap-around rápido
    
    # Simula primeira volta
    rb.commit(0)
    assert rb.can_read(0) == True
    
    # Simula segunda volta (seq 4)
    # O slot 0 & 3 ainda contém '0' no array available.
    # Se fosse booleano, rb.can_read(4) retornaria True (erro).
    # Com a verificação de sequência, rb.can_read(4) deve ser False.
    assert rb.can_read(4) == False, "Falha: dirty read detectado na segunda volta!"
    
    rb.commit(4)
    assert rb.can_read(4) == True, "Falha: commit na segunda volta não reconhecido"
    
    print("Teste de Wrap-around e Dirty Read: SUCESSO")

test_wrap_around_and_dirty_read()