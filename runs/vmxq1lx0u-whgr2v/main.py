import time
import array

def profile_memory_access(size=10**6, stride=64, total_accesses=10**5):
    """
    Mede o tempo para realizar um número fixo de acessos (total_accesses)
    com um determinado stride.
    """
    # Criamos um array grande o suficiente para exceder caches L1/L2
    data = array.array('q', [i for i in range(size)])
    
    start = time.perf_counter()
    # Forçamos o mesmo número de acessos em ambos os casos
    # O índice é calculado para nunca estourar o tamanho do array
    for i in range(total_accesses):
        idx = (i * stride) % size
        _ = data[idx]
    duration = time.perf_counter() - start
    return duration

def run_stress_test():
    # Nível de estresse: 100k acessos em um array de 10 milhões de elementos
    N = 100000
    size = 10**7
    
    # Cenário 1: Alta localidade (stride=1)
    t_seq = profile_memory_access(size, stride=1, total_accesses=N)
    # Cenário 2: Baixa localidade (stride=1024 - força cache line miss)
    t_stride = profile_memory_access(size, stride=1024, total_accesses=N)
    
    print(f"Tempo Sequencial (Cache-friendly): {t_seq:.6f}s")
    print(f"Tempo com Stride (Cache-miss heavy): {t_stride:.6f}s")
    
    # Correção da lógica: t_stride deve ser maior que t_seq
    degradation = t_stride / t_seq
    print(f"Fator de degradação: {degradation:.2f}x")
    
    # Validação: Em arquiteturas modernas, o custo de memória principal 
    # vs cache L1/L2 é tipicamente > 2x para acessos aleatórios.
    assert degradation > 1.5, f"O motor falhou em detectar o gargalo (degradação: {degradation:.2f}x)"
    print("Sucesso: Gargalo de cache identificado com precisão.")

if __name__ == "__main__":
    run_stress_test()