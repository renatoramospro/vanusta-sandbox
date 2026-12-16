import subprocess
import re

class EnergyEstimator:
    def __init__(self):
        # Pesos (Joules por unidade de evento) baseados em modelos de literatura (ex: Intel Haswell/Skylake)
        # E_total = E_static + (w_cyc * cycles) + (w_inst * instructions) + (w_miss * cache_misses)
        self.weights = {
            'static': 0.0000005,  # Consumo base por segundo (J/s)
            'cycles': 1e-10,      # Energia por ciclo
            'instructions': 5e-11,# Energia por instrução
            'cache-misses': 1e-8  # Energia por cache miss (acesso à RAM)
        }

    def parse_perf(self, perf_output):
        data = {'cycles': 0, 'instructions': 0, 'cache-misses': 0, 'seconds': 0.0}
        # Regex para extrair valores do perf stat
        patterns = {
            'cycles': r'(\d+)\s+cycles',
            'instructions': r'(\d+)\s+instructions',
            'cache-misses': r'(\d+)\s+cache-misses',
            'seconds': r'(\d+\.\d+)\s+seconds time elapsed'
        }
        for key, pattern in patterns.items():
            match = re.search(pattern, perf_output)
            if match:
                data[key] = float(match.group(1).replace(',', ''))
        return data

    def estimate(self, cmd):
        result = subprocess.run(
            ["perf", "stat", "-e", "cycles,instructions,cache-misses", "python3", "-c", cmd],
            capture_output=True, text=True
        )
        metrics = self.parse_perf(result.stderr)
        
        # Cálculo: E = P_static * t + w_c*C + w_i*I + w_m*M
        energy = (self.weights['static'] * metrics['seconds'] +
                  self.weights['cycles'] * metrics['cycles'] +
                  self.weights['instructions'] * metrics['instructions'] +
                  self.weights['cache-misses'] * metrics['cache-misses'])
        
        return energy, metrics

# Teste dos 3 cenários
estimator = EnergyEstimator()
scenarios = {
    "CPU-bound (ALU)": "sum(i*i for i in range(1000000))",
    "I/O-bound (Cache Misses)": "import random; x = [random.random() for _ in range(100000)]; [x[random.randint(0, 99999)] for _ in range(10000)]",
    "Sleep (Static)": "import time; time.sleep(0.5)"
}

for name, cmd in scenarios.items():
    energy, metrics = estimator.estimate(cmd)
    print(f"--- {name} ---")
    print(f"Estimativa: {energy:.6f} Joules")
    print(f"Métricas: {metrics}")