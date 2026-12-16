import time
import numpy as np

def test_cache_locality():
    size = 10**7
    arr = np.zeros(size, dtype=np.int64)
    
    # Caso 1: Acesso Sequencial (Alta localidade espacial)
    start = time.perf_counter()
    for i in range(0, size, 8): # Acessa cada linha de cache (64 bytes)
        arr[i] = 1
    end_seq = time.perf_counter() - start
    
    # Caso 2: Acesso com Stride (Baixa localidade, força cache misses)
    # Stride de 1024 elementos (8KB) força o estouro da linha de cache
    start = time.perf_counter()
    for i in range(0, size, 1024):
        arr[i] = 1
    end_stride = time.perf_counter() - start
    
    print(f"Tempo Sequencial: {end_seq:.4f}s")
    print(f"Tempo com Stride: {end_stride:.4f}s")
    print(f"Fator de degradação: {end_stride/end_seq:.2f}x")

if __name__ == "__main__":
    test_cache_locality()