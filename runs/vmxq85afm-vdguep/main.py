import time
import threading
import ctypes

# Simulação de estrutura com e sem padding para ilustrar o conceito
class PaddedCursor:
    def __init__(self):
        # Padding para isolar o valor em uma linha de cache (simulado)
        self.padding1 = [0] * 8 
        self.value = 0
        self.padding2 = [0] * 8

class SimpleCursor:
    def __init__(self):
        self.value = 0

def stress_test(cursor, iterations):
    for _ in range(iterations):
        cursor.value += 1

# Teste de contenção
iters = 1_000_000
c1 = SimpleCursor()
c2 = PaddedCursor()

start = time.perf_counter()
t1 = threading.Thread(target=stress_test, args=(c1, iters))
t2 = threading.Thread(target=stress_test, args=(c1, iters))
t1.start(); t2.start(); t1.join(); t2.join()
print(f"Sem Padding: {time.perf_counter() - start:.4f}s")

start = time.perf_counter()
t1 = threading.Thread(target=stress_test, args=(c2, iters))
t2 = threading.Thread(target=stress_test, args=(c2, iters))
t1.start(); t2.start(); t1.join(); t2.join()
print(f"Com Padding: {time.perf_counter() - start:.4f}s")