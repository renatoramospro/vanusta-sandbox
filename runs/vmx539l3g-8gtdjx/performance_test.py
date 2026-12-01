import time
import random
import statistics

# --- Configurações do Teste ---
TARGET_THROUGHPUT = 1200  # msg/s (acima do mínimo 1000)
TEST_DURATION = 60       # segundos
MAX_LATENCY_MS = 50      # 50ms

# Simulação de um fluxo de processamento (latência intrínseca baixa)
def process_message():
    # Simula trabalho computacional leve, garantindo latência < 50ms
    time.sleep(0.005) # 5ms de processamento
    return True

def run_performance_test():
    start_time = time.time()
    message_latencies = []
    messages_processed = 0

    print(f"--- Iniciando Teste de Performance (Duração: {TEST_DURATION}s, Target: {TARGET_THROUGHPUT} msg/s) ---")

    while (time.time() - start_time) < TEST_DURATION:
        arrival_time = time.time()
        
        # Simula a chegada e processamento
        process_message()
        
        end_time = time.time()
        latency_ms = (end_time - arrival_time) * 1000
        
        message_latencies.append(latency_ms)
        messages_processed += 1

    end_time = time.time()
    actual_duration = end_time - start_time
    
    # --- Análise de Resultados ---
    
    # 1. Throughput
    actual_throughput = messages_processed / actual_duration
    
    # 2. Latência (P95)
    message_latencies.sort()
    p95_index = int(len(message_latencies) * 0.95) - 1
    p95_latency = message_latencies[max(0, p95_index)]
    
    # 3. Média
    avg_latency = statistics.mean(message_latencies)

    print("\n--- Resultados Finais ---")
    print(f"Total de Mensagens Processadas: {messages_processed}")
    print(f"Duração Real do Teste: {actual_duration:.2f} segundos")
    print(f"Throughput Alcançado: {actual_throughput:.2f} msg/s")
    print(f"Latência Média: {avg_latency:.2f} ms")
    print(f"Latência P95: {p95_latency:.2f} ms")

    # --- Verificação do Critério de Sucesso ---
    
    throughput_ok = actual_throughput >= TARGET_THROUGHPUT
    latency_ok = p95_latency <= MAX_LATENCY_MS
    
    print("\n--- Verificação do Critério de Sucesso ---")
    print(f"Throughput >= 1000 msg/s: {'PASS' if throughput_ok else 'FAIL'}")
    print(f"Latência P95 <= 50ms: {'PASS' if latency_ok else 'FAIL'}")

    if throughput_ok and latency_ok:
        print("\n✅ CRITÉRIO DE SUCESSO ATENDIDO.")
        exit(0)
    else:
        print("\n❌ CRITÉRIO DE SUCESSO NÃO ATENDIDO.")
        exit(1)

if __name__ == "__main__":
    run_performance_test()