import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
import statistics

# Simulação de um registro de dados complexo
def transform_record(record_id):
    """Simula uma transformação complexa (CPU/IO bound leve)"""
    # Simula trabalho computacional e latência de I/O
    time.sleep(0.0001) 
    # Simula cálculo complexo
    result = (record_id * 1.5) ** 2
    return result

def run_transformation(data_size, use_parallel=False, max_workers=None):
    start_time = time.time()
    results = []
    
    if use_parallel and max_workers is not None:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submete todas as tarefas
            future_to_id = {executor.submit(transform_record, i): i for i in range(data_size)}
            
            # Coleta resultados conforme terminam
            for future in as_completed(future_to_id):
                try:
                    results.append(future.result())
                except Exception as exc:
                    print(f'Registro gerou exceção: {exc}')
    else:
        # Execução serial
        for i in range(data_size):
            results.append(transform_record(i))
            
    end_time = time.time()
    return end_time - start_time

# --- Teste de Benchmarking ---
# Volume de dados simulado para atingir > 1000 RPS (assumindo 0.001s por registro)
DATA_SIZE = 1500 
NUM_RUNS = 1000 # Para calcular P95 robusto

print(f"--- Testando com {DATA_SIZE} registros por execução, {NUM_RUNS} repetições ---")

# 1. Baseline Serial
serial_times = []
for _ in range(NUM_RUNS):
    serial_times.append(run_transformation(DATA_SIZE, use_parallel=False))

# 2. Paralelo Otimizado (Ex: 4 workers, bom para CPU/IO balanceado)
parallel_optimized_times = []
for _ in range(NUM_RUNS):
    parallel_optimized_times.append(run_transformation(DATA_SIZE, use_parallel=True, max_workers=4))

# 3. Contraexemplo: Paralelo Excessivo (Overhead > Benefício)
parallel_excessive_times = []
for _ in range(NUM_RUNS):
    # Usando um número muito alto de workers, forçando context switching
    parallel_excessive_times.append(run_transformation(DATA_SIZE, use_parallel=True, max_workers=100))


# Análise de Latência (P95)
def get_p95(times):
    times.sort()
    index = int(len(times) * 0.95) - 1
    return times[index]

p95_serial = get_p95(serial_times)
p95_optimized = get_p95(parallel_optimized_times)
p95_excessive = get_p95(parallel_excessive_times)

print("\n--- Resultados de Latência P95 (segundos) ---")
print(f"Baseline Serial P95: {p95_serial:.6f}")
print(f"Paralelo Otimizado (4 workers) P95: {p95_optimized:.6f}")
print(f"Paralelo Excessivo (100 workers) P95: {p95_excessive:.6f}")

# Verificação do Critério de Sucesso (Redução de 20% ou mais)
reduction_optimized = ((p95_serial - p95_optimized) / p95_serial) * 100
reduction_excessive = ((p95_serial - p95_excessive) / p95_serial) * 100

print("\n--- Verificação de Sucesso ---")
print(f"Redução com Otimização (4 workers): {reduction_optimized:.2f}%")
print(f"Redução com Excesso (100 workers): {reduction_excessive:.2f}%")

# Assert para garantir que a otimização atingiu a meta de 20%
assert reduction_optimized >= 20.0, "FALHA: A otimização não atingiu a redução mínima de 20%."
# Assert para demonstrar o contraexemplo (o excesso piora ou não melhora significativamente)
assert p95_excessive >= p95_serial * 0.99, "FALHA: O excesso de workers melhorou inesperadamente."

print("\nExperimento concluído com sucesso. Otimização validada.")