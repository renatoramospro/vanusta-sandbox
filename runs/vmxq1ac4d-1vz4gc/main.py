import time
import array

def profile_memory_access(size=10**6, stride=1):
    # Usamos array.array para garantir contiguidade na memória (semelhante a C)
    data = array.array('q', [i for i in range(size)])
    
    start = time.perf_counter()
    # Simulação de acesso:
    # stride=1: Acesso sequencial (alta localidade espacial)
    # stride=16: Acesso esparso (baixa localidade, força cache misses)
    for i in range(0, size, stride):
        _ = data[i]
    duration = time.perf_counter() - start
    return duration

def run_stress_test():
    size = 2 * 10**6
    # Cenário 1: Alta localidade
    t_seq = profile_memory_access(size, stride=1)
    # Cenário 2: Baixa localidade (estresse de cache)
    t_stride = profile_memory_access(size, stride=64)
    
    print(f"Tempo Sequencial (Cache-friendly): {t_seq:.6f}s")
    print(f"Tempo com Stride (Cache-miss heavy): {t_stride:.6f}s")
    
    # Validação: O fator de degradação deve ser significativo
    degradation = t_stride / t_seq
    print(f"Fator de degradação: {degradation:.2f}x")
    
    # Precisão: Se o fator for > 2.0, identificamos um gargalo de cache com sucesso
    assert degradation > 2.0, "O motor falhou em detectar o gargalo de cache"
    print("Sucesso: Gargalo de cache identificado.")

if __name__ == "__main__":
    run_stress_test()