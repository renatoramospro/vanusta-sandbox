import time
import random
import statistics

# Parâmetros definidos
TARGET_LATENCY_MS = 50
EVENT_SIZE_KB = 1
NUM_EVENTS = 10000
JITTER_MIN_MS = 10
JITTER_MAX_MS = 100
PACKET_LOSS_RATE = 0.001 # 0.1%

def simulate_network_delay(base_delay_ms):
    """Simula atraso com jitter."""
    jitter = random.uniform(JITTER_MIN_MS, JITTER_MAX_MS)
    return base_delay_ms + jitter

def simulate_event_processing(base_processing_ms):
    """Simula processamento no Edge (Flink)."""
    # Assumimos que o processamento é rápido, mas variável
    return random.uniform(base_processing_ms * 0.8, base_processing_ms * 1.2)

def run_simulation():
    latencies = []
    
    # Latência base esperada (ex: 5ms transporte + 20ms processamento + 25ms overhead)
    BASE_TRANSPORT_MS = 5
    BASE_PROCESSING_MS = 20
    
    print(f"--- Iniciando Simulação de {NUM_EVENTS} eventos ---")
    
    for i in range(NUM_EVENTS):
        # 1. Simular Perda de Pacote
        if random.random() < PACKET_LOSS_RATE:
            # Ignora o evento (contabiliza perda)
            continue
        
        # 2. Simular Latência de Rede (Jitter)
        network_delay = simulate_network_delay(BASE_TRANSPORT_MS)
        
        # 3. Simular Processamento no Edge
        processing_time = simulate_event_processing(BASE_PROCESSING_MS)
        
        # Latência End-to-End (simulada)
        total_latency = network_delay + processing_time
        latencies.append(total_latency)

    # Análise de Resultados
    if not latencies:
        print("ERRO: Nenhum evento foi processado (perda total).")
        return

    # Cálculo de estatísticas
    p95 = statistics.quantiles(latencies, n=100)[94]
    mean_latency = statistics.mean(latencies)
    data_loss = 1.0 - (len(latencies) / NUM_EVENTS)
    
    print("\n--- Relatório de Validação ---")
    print(f"Total de Eventos Enviados: {NUM_EVENTS}")
    print(f"Eventos Processados: {len(latencies)}")
    print(f"Taxa de Perda de Dados: {data_loss * 100:.2f}% (Meta < 1%)")
    print(f"Latência Média (P50): {mean_latency:.2f} ms")
    print(f"Latência P95: {p95:.2f} ms (Meta <= 50 ms)")

    # Verificação dos Critérios de Sucesso
    if p95 <= TARGET_LATENCY_MS and data_loss < 0.01:
        print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: Latência e Perda dentro dos limites.")
    else:
        print("\n❌ CRITÉRIO DE SUCESSO FALHOU: Revisar parâmetros de rede/processamento.")

if __name__ == "__main__":
    run_simulation()