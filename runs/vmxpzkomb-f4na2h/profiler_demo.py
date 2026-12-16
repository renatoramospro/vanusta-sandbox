import subprocess
import time

def run_workload(cmd):
    # Simula a coleta de PMU (Performance Monitoring Unit) via perf
    # Medimos ciclos e cache-misses, que possuem pesos energéticos diferentes
    result = subprocess.run(
        ["perf", "stat", "-e", "cycles,cache-misses", "python3", "-c", cmd],
        capture_output=True, text=True, stderr=subprocess.PIPE
    )
    return result.stderr

# Cenário 1: CPU-bound (cálculo simples)
print("--- Cenário 1: CPU-bound (Loop simples) ---")
print(run_workload("sum(range(1000000))"))

# Cenário 2: I/O-bound (Acesso a memória/cache)
print("\n--- Cenário 2: I/O-bound (Acesso a lista grande) ---")
print(run_workload("x = [i for i in range(1000000)]; y = x[::100]"))

# Equívoco comum: "O consumo é proporcional apenas ao tempo de execução"
# Demonstração: O tempo pode ser similar, mas o perfil de hardware (cache-misses) é drasticamente diferente.