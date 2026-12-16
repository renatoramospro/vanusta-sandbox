import subprocess
import os

def run_workload(cmd, name):
    print(f"--- Cenário: {name} ---")
    # Correção: Removido stderr=subprocess.PIPE pois capture_output=True já o faz
    result = subprocess.run(
        ["perf", "stat", "-e", "cycles,instructions,cache-misses", "python3", "-c", cmd],
        capture_output=True, text=True
    )
    return result.stderr

# 1. CPU-bound: Alta densidade de instruções aritméticas
run_workload("sum(i*i for i in range(1000000))", "CPU-bound")

# 2. I/O-bound: Alta latência de memória (cache misses)
run_workload("import random; x = [random.random() for _ in range(1000000)]; [x[random.randint(0, 999999)] for _ in range(100000)]", "I/O-bound")

# 3. Mixed: Carga variável (simulando alternância de processamento e espera)
run_workload("import time; [sum(range(1000)) for _ in range(100)]; time.sleep(0.1)", "Mixed-Load")

def check_rapl_support():
    path = "/sys/class/powercap/intel-rapl"
    if os.path.exists(path):
        print("\n[Status] RAPL disponível para calibração.")
    else:
        print("\n[Status] RAPL não encontrado. Calibração física requer acesso a hardware bare-metal.")

check_rapl_support()