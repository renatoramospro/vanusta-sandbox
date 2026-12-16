import subprocess
import os

def run_benchmark():
    # Código C para o benchmark (loop denso)
    c_code = """
    #include <stdio.h>
    int main() {
        long sum = 0;
        long arr[10000];
        for(int i=0; i<10000; i++) arr[i] = i;
        for(int i=0; i<10000; i++) sum += arr[i];
        return 0;
    }
    """
    with open("bench.c", "w") as f: f.write(c_code)
    subprocess.run(["gcc", "-O0", "bench.c", "-o", "bench"], check=True)
    
    # Executa perf para coletar métricas reais
    cmd = "perf stat -e cycles,instructions,stalled-cycles-backend,branch-misses ./bench"
    result = subprocess.run(cmd.split(), stderr=subprocess.PIPE, text=True)
    
    # Parsing simplificado da saída do perf
    output = result.stderr
    metrics = {}
    for line in output.split('\n'):
        parts = line.split()
        if len(parts) > 1:
            if 'cycles' in parts[1]: metrics['cycles'] = int(parts[0].replace(',', ''))
            if 'instructions' in parts[1]: metrics['instructions'] = int(parts[0].replace(',', ''))
            if 'stalled-cycles-backend' in parts[1]: metrics['stalls'] = int(parts[0].replace(',', ''))
    
    return metrics

# Execução e Validação
try:
    data = run_benchmark()
    # Modelo: Ciclos estimados = Instruções + Stalls (Backend)
    # O IPC ideal é 1, logo Ciclos = Instruções. Stalls são o custo extra.
    model_cycles = data['instructions'] + data['stalls']
    error = abs(model_cycles - data['cycles']) / data['cycles']
    
    print(f"PMU Cycles: {data['cycles']}")
    print(f"Model Estimated Cycles: {model_cycles}")
    print(f"Erro Relativo: {error:.4f}")
    
    assert error < 0.05, f"Erro {error} acima de 5%"
    print("Sucesso: Precisão dentro da margem de 95%.")
except Exception as e:
    print(f"Erro na execução: {e}")