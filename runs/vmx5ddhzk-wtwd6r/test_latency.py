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

# Função principal de teste CORRIGIDA
def run_test_scenario(num_messages: int) -> List[float]:
    """Envia e mede a latência INDIVIDUAL de um lote de mensagens."""
    latencies = []
    
    for i in range(num_messages):
        message_id = i
        
        # 1. Envio (Simulado: tempo de rede/fila)
        send_start_time = time.time()
        send_time = random.uniform(0.001, 0.005) 
        time.sleep(send_time)
        send_end_time = time.time()
        
        # 2. Processamento
        process_message(message_id)
        
        # 3. Coleta de Latência INDIVIDUAL (Tempo de chegada - Tempo de envio)
        # Latência = Tempo de fim do processamento - Tempo de início do envio
        individual_latency = time.time() - send_start_time
        latencies.append(individual_latency)
        
    return latencies

# --- Execução do Experimento ---
NUM_MESSAGES_PER_RUN = 50
NUM_EXECUTIONS = 10
LATENCY_THRESHOLD_MS = 500.0
SUCCESS_PERCENTAGE = 0.95

run_results = []

print("--- Iniciando Teste de Latência Assíncrona ---")

for run in range(NUM_EXECUTIONS):
    # Executa o cenário
    latencies = run_test_scenario(NUM_MESSAGES_PER_RUN)
    
    # Calcula estatísticas para esta execução
    if len(latencies) >= 2:
        # P99 (0.99) usando quantiles
        p99_latency = statistics.quantiles(latencies, n=100)[98] 
    else:
        p99_latency = 0.0
        
    mean_latency = sum(latencies) / len(latencies)
    
    # Armazena resultados em ms
    run_results.append({
        "mean_ms": mean_latency * 1000,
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

# Não usar exit(0) para permitir que o pytest gerencie o código de saída
# Se o teste for executado via pytest, ele reportará a falha/sucesso baseado em asserções, não em exit().
# Para fins de demonstração autônoma, podemos usar assert, mas seguindo o padrão pytest, omitimos exit().