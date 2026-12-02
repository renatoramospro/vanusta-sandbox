import time
import random
import statistics
import pytest
from typing import List

# Simulação do Core de Processamento
def process_message(message_id: int) -> float:
    """Simula o tempo de processamento interno (variável)."""
    # Simula latência de processamento entre 50ms e 300ms
    processing_time = random.uniform(0.05, 0.30)
    time.sleep(processing_time)
    return processing_time

# Função que simula o envio e mede a latência INDIVIDUAL
def run_single_scenario(num_messages: int) -> List[float]:
    """Envia e mede a latência INDIVIDUAL de um lote de mensagens."""
    latencies = []
    
    for i in range(num_messages):
        message_id = i
        
        # 1. Envio (Simulado: tempo de rede/fila)
        send_start_time = time.time()
        # Simula tempo de envio curto
        send_time = random.uniform(0.001, 0.005) 
        time.sleep(send_time)
        send_end_time = time.time()
        
        # 2. Processamento
        process_message(message_id)
        
        # 3. Coleta de Latência INDIVIDUAL
        # Latência = Tempo de fim do processamento - Tempo de início do envio
        individual_latency = time.time() - send_start_time
        latencies.append(individual_latency)
        
    return latencies

# --- Teste Principal para Pytest ---
def test_latency_quantification():
    """
    Executa 10 cenários de teste e verifica se P99 < 500ms em 95% das execuções.
    """
    NUM_MESSAGES_PER_RUN = 50
    NUM_EXECUTIONS = 10
    LATENCY_THRESHOLD_MS = 500.0
    SUCCESS_PERCENTAGE = 0.95
    
    run_results = []

    for run in range(NUM_EXECUTIONS):
        # Executa o cenário
        latencies = run_single_scenario(NUM_MESSAGES_PER_RUN)
        
        # Calcula estatísticas para esta execução
        if len(latencies) >= 2:
            # P99 (0.99) usando quantiles
            p99_latency = statistics.quantiles(latencies, n=100)[98] # 100 pontos, índice 98 é o 99%
            mean_latency = statistics.mean(latencies)
            
            run_results.append({
                "mean_ms": mean_latency * 1000,
                "p99_ms": p99_latency * 1000
            })
        else:
            # Caso de borda: número insuficiente de mensagens
            pytest.fail("Número insuficiente de mensagens para cálculo estatístico.")

    # --- Verificação do Critério de Sucesso ---
    p99_failures = 0
    for result in run_results:
        if result["p99_ms"] >= LATENCY_THRESHOLD_MS:
            p99_failures += 1

    success_rate = 1.0 - (p99_failures / NUM_EXECUTIONS)
    
    # Assertiva final que valida o critério de sucesso do negócio
    assert success_rate >= SUCCESS_PERCENTAGE, \
        f"Falha no critério de sucesso: Taxa de sucesso foi {success_rate*100:.2f}%, mas era necessário >= {SUCCESS_PERCENTAGE*100:.0f}%."

    # Impressão observável para verificação manual (não afeta o código de saída do pytest)
    print("\n--- Relatório Final de Sucesso ---")
    print(f"Total de Execuções: {NUM_EXECUTIONS}")
    print(f"Execuções com P99 >= {LATENCY_THRESHOLD_MS}ms: {p99_failures}")
    print(f"Taxa de Sucesso (P99 < {LATENCY_THRESHOLD_MS}ms): {success_rate * 100:.2f}%")