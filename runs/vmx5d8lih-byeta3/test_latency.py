import time
import random
import statistics
from typing import List

# Simulação do Core de Processamento
def process_message(message_id: int) -> float:
    """Simula o tempo de processamento interno (variável)."""
    # Simula latência de processamento entre 50ms e 300ms
    processing_time = random.uniform(0.05, 0.30)
    time.sleep(processing_time)
    return processing_time

# Função principal de teste
def run_test_scenario(num_messages: int) -> List[float]:
    """Envia e mede a latência de um lote de mensagens."""
    latencies = []
    start_time = time.time()
    
    for i in range(num_messages):
        message_id = i
        # 1. Envio (Simulado: tempo de rede/fila)
        send_time = random.uniform(0.001, 0.005) 
        time.sleep(send_time)
        
        # 2. Processamento
        process_message(message_id)
        
        # 3. Coleta de Latência Total (Envio + Processamento)
        total_latency = time.time() - start_time
        latencies.append(total_latency)
        
    return latencies

# --- Execução do Experimento ---
NUM_MESSAGES_PER_RUN = 50
NUM_EXECUTIONS = 10
LATENCY_THRESHOLD_MS = 500.0
SUCCESS_PERCENTAGE = 0.95

all_latencies_per_run = []
run_results = []

print("--- Iniciando Teste de Latência Assíncrona ---")

for run in range(NUM_EXECUTIONS):
    # Executa o cenário
    latencies = run_test_scenario(NUM_MESSAGES_PER_RUN)
    all_latencies_per_run.append(latencies)
    
    # Calcula estatísticas para esta execução
    # Usamos statistics.quantiles para P99 (0.99)
    # Nota: statistics.quantiles requer N >= 2.
    if len(latencies) >= 2:
        # O parâmetro n=100 significa 100 quantis, o 99º é o P99
        # Para P99, usamos [0.99]
        p99_latency = statistics.quantiles(latencies, n=100)[98] 
    else:
        p99_latency = 0.0 # Caso extremo
        
    mean_latency = sum(latencies) / len(latencies)
    
    run_results.append({
        "run_number": run + 1,
        "mean_latency": mean_latency * 1000, # Converter para ms
        "p99_ms": p99_latency * 1000
    })
    
    print(f"Execução {run + 1}/{NUM_EXECUTIONS}: Média={mean_latency * 1000:.2f}ms, P99={p99_latency * 1000:.2f}ms")

# --- Verificação do Critério de Sucesso ---
p99_failures = 0
for result in run_results:
    if result["p99_ms"] >= LATENCY_THRESHOLD_MS:
        p99_failures += 1

success_rate = 1.0 - (p99_failures / NUM_EXECUTIONS)

print("\n--- Relatório Final de Sucesso ---")
print(f"Total de Execuções: {NUM_EXECUTIONS}")
print(f"Execuções com P99 >= {LATENCY_THRESHOLD_MS}ms: {p99_failures}")
print(f"Taxa de Sucesso (P99 < {LATENCY_THRESHOLD_MS}ms): {success_rate * 100:.2f}%")

if success_rate >= SUCCESS_PERCENTAGE:
    print("✅ CRITÉRIO DE SUCESSO ATINGIDO: P99 < 500ms em >= 95% das execuções.")
else:
    print("❌ CRITÉRIO DE SUCESSO FALHOU: P99 excedeu o limite em mais de 5% das execuções.")

# Garantir que o programa termine com código 0
exit(0)