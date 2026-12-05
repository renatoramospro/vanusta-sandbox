import time
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
import statistics
import math

# --- Parâmetros de Teste Corrigidos para evitar Timeout ---
DATA_SIZE = 1500 
NUM_RUNS = 20 
OPTIMAL_WORKERS = 4
EXCESSIVE_WORKERS = 100

# Simulação de um registro de dados complexo
def transform_record(record_id):
    """Simula uma transformação complexa (CPU/IO bound leve)"""
    # Simula trabalho computacional e latência de I/O (0.1ms)
    time.sleep(0.0001) 
    # Simula cálculo complexo
    result = (record_id * 1.5) ** 2
    return result

def run_transformation_batch(data_size, max_workers):
    """Executa a transformação para um conjunto de dados e retorna o tempo de execução."""
    start_time = time.time()
    
    if max_workers == 1:
        # Execução Serial
        for i in range(data_size):
            transform_record(i)
    else:
        # Execução Paralela
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(transform_record, i) for i in range(data_size)]
            for future in as_completed(futures):
                future.result()
                
    end_time = time.time()
    return end_time - start_time

def get_p95(times):
    """Calcula o P95 de uma lista de tempos."""
    if not times:
        return 0.0
    times.sort()
    index = math.ceil(0.95 * len(times)) - 1
    return times[index]

def benchmark():
    """Executa o benchmark NUM_RUNS vezes e coleta todos os tempos."""
    all_times_serial = []
    all_times_optimized = []
    all_times_excessive = []

    print(f"Iniciando benchmark com {DATA_SIZE} registros por execução, {NUM_RUNS} repetições.")

    # 1. Baseline Serial
    for _ in range(NUM_RUNS):
        all_times_serial.append(run_transformation_batch(DATA_SIZE, 1))
    p95_serial = get_p95(all_times_serial)

    # 2. Paralelo Otimizado (4 workers)
    for _ in range(NUM_RUNS):
        all_times_optimized.append(run_transformation_batch(DATA_SIZE, OPTIMAL_WORKERS))
    p95_optimized = get_p95(all_times_optimized)

    # 3. Paralelo Excessivo (100 workers)
    for _ in range(NUM_RUNS):
        all_times_excessive.append(run_transformation_batch(DATA_SIZE, EXCESSIVE_WORKERS))
    p95_excessive = get_p95(all_times_excessive)

    # --- Resultados ---
    print("\n--- Resultados de Latência P95 (segundos) ---")
    print(f"Baseline Serial P95: {p95_serial:.6f}")
    print(f"Paralelo Otimizado ({OPTIMAL_WORKERS} workers) P95: {p95_optimized:.6f}")
    print(f"Paralelo Excessivo ({EXCESSIVE_WORKERS} workers) P95: {p95_excessive:.6f}")

    # --- Verificação de Sucesso ---
    reduction_optimized = ((p95_serial - p95_optimized) / p95_serial) * 100
    reduction_excessive = ((p95_serial - p95_excessive) / p95_serial) * 100
    
    print("\n--- Verificação de Sucesso ---")
    print(f"Redução com Otimização ({OPTIMAL_WORKERS} workers): {reduction_optimized:.2f}%")
    print(f"Redução com Excesso ({EXCESSIVE_WORKERS} workers): {reduction_excessive:.2f}%")

    # Assert 1: Critério de Sucesso (Meta de 20% de redução)
    assert reduction_optimized >= 20.0, "FALHA: A otimização não atingiu a redução mínima de 20%."

    # Assert 2: Contraexemplo de Tuning Correto
    # O excesso não deve ser *significativamente* melhor que o otimizado.
    # Definimos "significativamente melhor" como mais de 5% de melhoria relativa sobre o otimizado.
    # Se p95_excessive < p95_optimized * 0.95, significa que o excesso é muito melhor.
    # Queremos que p95_excessive >= p95_optimized * 0.95
    
    # Se o excesso for melhor que 5% do otimizado, consideramos sub-otimização do tuning.
    assert p95_excessive >= p95_optimized * 0.95, "FALHA: O excesso de workers melhorou significativamente mais que o otimizado (indicando sub-otimização do tuning)."

    print("\nExperimento concluído com sucesso. Otimização validada (>=20%) e tuning de concorrência correto (ganho marginal insignificante).")

if __name__ == "__main__":
    benchmark()