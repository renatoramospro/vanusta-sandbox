import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
import statistics

# --- Parâmetros de Teste Corrigidos para evitar Timeout ---
# DATA_SIZE ajustado para simular 1500 RPS em um batch de teste rápido
DATA_SIZE = 1500 
# NUM_RUNS reduzido para garantir que o tempo total de benchmark seja baixo
NUM_RUNS = 20 
# Workers otimizados (próximo ao número de núcleos lógicos)
OPTIMAL_WORKERS = 4
# Workers excessivos (para demonstrar o contraexemplo)
EXCESSIVE_WORKERS = 100

# Simulação de um registro de dados complexo
def transform_record(record_id):
    """Simula uma transformação complexa (CPU/IO bound leve)"""
    # Simula trabalho computacional e latência de I/O (0.1ms)
    time.sleep(0.0001) 
    # Simula cálculo complexo
    result = (record_id * 1.5) ** 2
    return result

def run_transformation(data_size, use_parallel=False, max_workers=None):
    start_time = time.time()
    
    if use_parallel and max_workers is not None:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submete todas as tarefas
            future_to_id = {executor.submit(transform_record, i): i for i in range(data_size)}
            
            # Coleta resultados conforme terminam
            for future in as_completed(future_to_id):
                future.result() # Garante que a exceção seja propagada se houver
    else:
        # Execução Serial
        for i in range(data_size):
            transform_record(i)
            
    end_time = time.time()
    return end_time - start_time

# --- Execução do Benchmark ---
serial_times = []
parallel_optimized_times = []
parallel_excessive_times = []

print(f"Iniciando benchmark com {DATA_SIZE} registros por execução, {NUM_RUNS} repetições.")

for _ in range(NUM_RUNS):
    # 1. Serial
    serial_times.append(run_transformation(DATA_SIZE, use_parallel=False))
    
    # 2. Paralelo Otimizado
    parallel_optimized_times.append(run_transformation(DATA_SIZE, use_parallel=True, max_workers=OPTIMAL_WORKERS))
    
    # 3. Paralelo Excessivo (Contraexemplo)
    parallel_excessive_times.append(run_transformation(DATA_SIZE, use_parallel=True, max_workers=EXCESSIVE_WORKERS))


# Análise de Latência (P95)
def get_p95(times):
    if not times:
        return 0.0
    times.sort()
    # Índice para P95 (95% do total)
    index = int(len(times) * 0.95) - 1
    # Garante que o índice não seja negativo se len(times) for muito pequeno
    return times[max(0, index)]

p95_serial = get_p95(serial_times)
p95_optimized = get_p95(parallel_optimized_times)
p95_excessive = get_p95(parallel_excessive_times)

print("\n--- Resultados de Latência P95 (segundos) ---")
print(f"Baseline Serial P95: {p95_serial:.6f}")
print(f"Paralelo Otimizado ({OPTIMAL_WORKERS} workers) P95: {p95_optimized:.6f}")
print(f"Paralelo Excessivo ({EXCESSIVE_WORKERS} workers) P95: {p95_excessive:.6f}")

# Verificação do Critério de Sucesso (Redução de 20% ou mais)
reduction_optimized = ((p95_serial - p95_optimized) / p95_serial) * 100
reduction_excessive = ((p95_serial - p95_excessive) / p95_serial) * 100

print("\n--- Verificação de Sucesso ---")
print(f"Redução com Otimização ({OPTIMAL_WORKERS} workers): {reduction_optimized:.2f}%")
print(f"Redução com Excesso ({EXCESSIVE_WORKERS} workers): {reduction_excessive:.2f}%")

# Assert para garantir que a otimização atingiu a meta de 20%
assert reduction_optimized >= 20.0, "FALHA: A otimização não atingiu a redução mínima de 20%."
# Assert para demonstrar o contraexemplo (o excesso piora ou não melhora significativamente)
# Aceitamos que ele não melhore mais do que 1% do serial para ser robusto contra pequenas variações
assert p95_excessive >= p95_serial * 0.99, "FALHA: O excesso de workers melhorou inesperadamente."

print("\nExperimento concluído com sucesso. Otimização validada e timeout evitado.")