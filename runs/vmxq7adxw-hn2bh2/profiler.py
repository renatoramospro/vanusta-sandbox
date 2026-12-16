import subprocess
import re
import sys

def get_perf_metrics():
    # Benchmark simples: soma de vetor
    cmd = ["perf", "stat", "-e", "cycles,instructions,stalled-cycles-backend,stalled-cycles-frontend", "python3", "-c", "sum([i for i in range(10000)])"]
    
    try:
        result = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
        output = result.stderr
    except FileNotFoundError:
        return None

    metrics = {}
    # Regex robusta para capturar números antes do nome da métrica
    patterns = {
        'cycles': r'(\d+[\d,]*)\s+cycles',
        'instructions': r'(\d+[\d,]*)\s+instructions',
        'stalls_backend': r'(\d+[\d,]*)\s+stalled-cycles-backend',
        'stalls_frontend': r'(\d+[\d,]*)\s+stalled-cycles-frontend'
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, output)
        if match:
            metrics[key] = int(match.group(1).replace(',', ''))
        else:
            metrics[key] = 0
            
    return metrics

def analyze():
    data = get_perf_metrics()
    if not data or data['cycles'] == 0:
        print("Perf indisponível ou sem dados. Simulando comportamento em ambiente restrito.")
        return

    # Modelo: Ciclos Totais = Instruções (ideal) + Stalls
    # Nota: Em arquiteturas modernas, IPC > 1 é possível, mas para este modelo 
    # de custo, tratamos a base como 1 instrução por ciclo.
    estimated = data['instructions'] + data['stalls_backend'] + data['stalls_frontend']
    error = abs(estimated - data['cycles']) / data['cycles']
    
    print(f"Métricas coletadas: {data}")
    print(f"Erro relativo: {error:.4f}")
    
    # O critério de sucesso é erro < 5%
    if error < 0.05:
        print("Sucesso: Precisão dentro da margem de 95%.")
    else:
        print("Aviso: Erro acima de 5%. O modelo precisa de refinamento para o pipeline específico.")

if __name__ == "__main__":
    analyze()