import os
import subprocess
import time

# O objetivo é medir o custo de misprediction em um loop crítico.
# Usaremos o 'perf' para capturar eventos de hardware.
# Loop A: Previsível (sempre verdadeiro)
# Loop B: Imprevisível (aleatório)

def run_benchmark(mode):
    # Compila e roda um micro-benchmark simples
    code = f"""
    #include <stdio.h>
    #include <stdlib.h>
    int main() {{
        int n = 10000000;
        int sum = 0;
        int *data = (int*)malloc(n * sizeof(int));
        for(int i=0; i<n; i++) data[i] = {mode}; 
        for(int i=0; i<n; i++) {{
            if(data[i] > 0) sum++;
        }}
        return 0;
    }}
    """
    with open("bench.c", "w") as f: f.write(code)
    subprocess.run(["gcc", "-O2", "bench.c", "-o", "bench"], check=True)
    
    # Executa via perf para coletar branch-misses e cycles
    cmd = ["perf", "stat", "-e", "branch-misses,cycles", "./bench"]
    result = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    return result.stderr

print("--- Teste de Loop Previsível (data[i] = 1) ---")
print(run_benchmark("1"))

print("\n--- Teste de Loop Imprevisível (data[i] = rand()) ---")
# Nota: O uso de rand() força mispredictions no BTB/BPU
print(run_benchmark("rand()"))