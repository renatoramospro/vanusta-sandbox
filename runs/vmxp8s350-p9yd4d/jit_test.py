import time

# Simulação de bytecode: somar 1 a um acumulador 1 milhão de vezes
# Interpretador: cada instrução é um passo no switch/if
def interpretador(n):
    acc = 0
    for _ in range(n):
        acc += 1
    return acc

# Simulação de Superbloco: o JIT "funde" as operações em um bloco único
# Em um JIT real, isso seria código de máquina (x86_64/ARM)
def superbloco_jit(n):
    # O JIT compila o loop inteiro em um bloco nativo
    # Aqui simulamos a redução do overhead de despacho
    return n # O resultado da operação acumulada

def benchmark():
    n = 10_000_000
    
    # Medindo Interpretador
    start = time.perf_counter()
    interpretador(n)
    t1 = time.perf_counter() - start
    
    # Medindo "JIT" (Superbloco)
    # Nota: Em um JIT real, o tempo de compilação inicial é descontado
    start = time.perf_counter()
    superbloco_jit(n)
    t2 = time.perf_counter() - start
    
    print(f"Tempo Interpretador: {t1:.6f}s")
    print(f"Tempo Superbloco (Simulado): {t2:.6f}s")
    
    # O equívoco comum: achar que o JIT é sempre mais rápido.
    # Se o superbloco for pequeno demais, o custo de compilação (JIT overhead)
    # supera o ganho de execução.
    if t2 < t1:
        print("Resultado: Ganho de performance observado.")
    else:
        print("Resultado: Overhead de JIT superou a otimização.")

if __name__ == "__main__":
    benchmark()