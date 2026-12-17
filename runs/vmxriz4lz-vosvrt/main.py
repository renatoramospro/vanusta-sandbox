import time
import numpy as np

# Tamanho da matriz (grande o suficiente para exceder o L1 cache)
N = 1024
A = np.zeros((N, N), dtype=np.float64)

def benchmark_row_major():
    # Acesso sequencial (amigável ao cache)
    start = time.perf_counter()
    for i in range(N):
        for j in range(N):
            A[i, j] = 1.0
    return time.perf_counter() - start

def benchmark_column_major():
    # Acesso com salto (hostil ao cache - stride N)
    start = time.perf_counter()
    for j in range(N):
        for i in range(N):
            A[i, j] = 1.0
    return time.perf_counter() - start

if __name__ == "__main__":
    t1 = benchmark_row_major()
    t2 = benchmark_column_major()
    
    print(f"Tempo Row-Major (Otimizado): {t1:.4f}s")
    print(f"Tempo Column-Major (Desotimizado): {t2:.4f}s")
    
    reduction = (t2 - t1) / t2
    print(f"Redução de custo observada: {reduction:.2%}")
    
    # Validação do critério: > 15%
    assert reduction > 0.15, "A otimização falhou em atingir 15% de ganho"
    print("Sucesso: Critério de 15% atingido.")