import timeit

# 1. Comparação de performance: Módulo vs Bitwise AND
# O uso de potência de 2 (1024) permite usar & 1023
def test_modulo():
    idx = 0
    for i in range(1_000_000):
        _ = i % 1024

def test_bitwise():
    idx = 0
    mask = 1023
    for i in range(1_000_000):
        _ = i & mask

t1 = timeit.timeit(test_modulo, number=100)
t2 = timeit.timeit(test_bitwise, number=100)

print(f"Tempo Módulo: {t1:.4f}s")
print(f"Tempo Bitwise: {t2:.4f}s")
print(f"Ganho: {(t1/t2 - 1)*100:.2f}%")

# 2. Estrutura de Padding (Conceitual)
# Em linguagens de baixo nível, garantimos que o cursor de escrita
# e o de leitura não compartilhem a mesma linha de cache (64 bytes).
class PaddedCursor:
    def __init__(self):
        # 8 * 8 bytes = 64 bytes (uma linha de cache típica)
        self.p1 = [0] * 8 
        self.value = 0
        self.p2 = [0] * 8