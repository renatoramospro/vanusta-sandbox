import time

class ArenaAllocator:
    def __init__(self, size):
        self.buffer = bytearray(size)
        self.offset = 0
        self.size = size

    def alloc(self, n):
        if self.offset + n > self.size:
            raise MemoryError("Arena exausta")
        start = self.offset
        self.offset += n
        return start # Retorna o índice no buffer

    def reset(self):
        self.offset = 0

# Demonstração de performance
arena = ArenaAllocator(1024 * 1024) # 1MB
start_time = time.perf_counter()

# Alocação de 100.000 blocos
for _ in range(100000):
    arena.alloc(8)

end_time = time.perf_counter()
print(f"Alocação de 100k blocos concluída em: {end_time - start_time:.4f} segundos")

# Liberação em lote (O(1))
arena.reset()
print(f"Arena resetada. Offset atual: {arena.offset}")