import time
import random

# Simulação de um evento de alta taxa
EVENT_RATE = 10000
SIMULATION_DURATION = 1  # 1 segundo para testar a média
TARGET_LATENCY_MS = 50

def simulate_processing(ingest_time):
    """Simula o processamento stateful do Flink."""
    # Simula latência de processamento (incluindo serialization/checkpointing)
    # A latência média deve ser muito baixa para atingir o alvo de 50ms para 99%
    processing_time = random.uniform(1, 10) / 1000.0  # 1ms a 10ms
    time.sleep(processing_time)
    # Retorna o tempo de atualização de estado
    return time.time()

def run_latency_test():
    ingest_times = []
    state_update_times = []
    
    start_time = time.time()
    count = 0
    
    while time.time() - start_time < SIMULATION_DURATION:
        ingest_time = time.time()
        ingest_times.append(ingest_time)
        
        state_update_time = simulate_processing(ingest_time)
        state_update_times.append(state_update_time)
        
        count += 1

    if not state_update_times:
        print("Nenhum evento processado.")
        return

    # Calcular latência para cada evento
    latencies = [state_update_times[i] - ingest_times[i] for i in range(len(state_update_times))]
    
    # Calcular percentis
    latencies.sort()
    p99_index = int(len(latencies) * 0.99) - 1
    p99_latency_ms = (latencies[p99_index] - ingest_times[p99_index]) * 1000
    
    print(f"Total de eventos simulados: {len(latencies)}")
    print(f"Latência P99 observada: {p99_latency_ms:.2f} ms")
    
    if p99_latency_ms <= TARGET_LATENCY_MS:
        print("✅ Critério de latência (P99 < 50ms) ATENDIDO na simulação.")
    else:
        print("❌ Critério de latência (P99 < 50ms) FALHOU na simulação.")

if __name__ == "__main__":
    run_latency_test()