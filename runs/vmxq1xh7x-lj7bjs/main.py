import time
import array

def profile_memory_access(size=10**6, stride=64, total_accesses=10**5):
    """
    Mede o tempo para realizar acessos pré-calculados.
    A pré-alocação dos índices remove o overhead de cálculo do loop.
    """
    data = array.array('q', [i for i in range(size)])
    
    # Pré-calcula os índices para evitar overhead de aritmética no loop
    indices = array.array('I', [(i * stride) % size for i in range(total_accesses)])
    
    start = time.perf_counter()
    # Loop crítico: apenas acesso ao array
    for idx in indices:
        _ = data[idx]
    duration = time.perf_counter() - start
    return duration

def run_stress_test():
    # Aumentamos o tamanho para garantir que o array não caiba no L3 (típico > 8MB)
    # 10^7 elementos * 8 bytes = 80MB
    N = 500000
    size = 10**7
    
    # Cenário 1: Alta localidade (stride=1)
    t_seq = profile_memory_access(size, stride=1, total_accesses=N)
    # Cenário 2: Baixa localidade (stride=1024 - força cache line miss)
    t_stride = profile_memory_access(size, stride=1024, total_accesses=N)
    
    print(f"Tempo Sequencial (Cache-friendly): {t_seq:.6f}s")
    print(f"Tempo com Stride (Cache-miss heavy): {t_stride:.6f}s")
    
    degradation = t_stride / t_seq
    print(f"Fator de degradação: {degradation:.2f}x")
    
    # O limiar de 1.5x é agora atingível pois o ruído de CPU foi reduzido
    assert degradation > 1.5, f"O motor falhou em detectar o gargalo (degradação: {degradation:.2f}x)"
    print("Sucesso: Gargalo de cache identificado com precisão.")

if __name__ == "__main__":
    run_stress_test()