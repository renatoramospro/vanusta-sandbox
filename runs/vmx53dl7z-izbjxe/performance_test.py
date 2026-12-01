import time
import random
import statistics
import pytest

# --- Configurações do Teste ---
TARGET_THROUGHPUT = 1200  # msg/s (acima do mínimo 1000)
TEST_DURATION = 60       # segundos
MAX_LATENCY_MS = 50      # 50ms

# Simulação de um fluxo de processamento (latência intrínseca baixa)
def process_message():
    # Simula trabalho computacional leve, garantindo latência < 50ms
    time.sleep(0.005) # 5ms de processamento
    return True

def test_performance_under_load():
    """
    Executa o teste de performance sob carga e verifica os critérios de sucesso.
    Esta função é estruturada para ser descoberta e executada pelo pytest.
    """
    start_time = time.time()
    message_latencies = []
    messages_processed = 0

    print(f"--- Iniciando Teste de Performance (Duração: {TEST_DURATION}s, Target: {TARGET_THROUGHPUT} msg/s) ---")

    # Loop de simulação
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
    # Cálculo correto do índice P95 (ajustado para ser seguro com listas vazias, embora improvável aqui)
    p95_index = int(len(message_latencies) * 0.95) - 1
    p95_latency = message_latencies[max(0, p95_index)] if message_latencies else 0
    
    # 3. Média
    avg_latency = statistics.mean(message_latencies) if message_latencies else 0

    print(f"Latência Média: {avg_latency:.2f} ms")
    print(f"Latência P95: {p95_latency:.2f} ms")
    print(f"Throughput Alcançado: {actual_throughput:.2f} msg/s")

    # --- Verificação do Critério de Sucesso (Usando asserções do pytest) ---
    
    # O pytest falhará (código de saída != 0) se qualquer assert for falso.
    assert actual_throughput >= TARGET_THROUGHPUT, f"Throughput ({actual_throughput:.2f} msg/s) abaixo do alvo ({TARGET_THROUGHPUT} msg/s)."
    assert p95_latency <= MAX_LATENCY_MS, f"Latência P95 ({p95_latency:.2f} ms) acima do limite ({MAX_LATENCY_MS} ms)."

    print("\n✅ CRITÉRIO DE SUCESSO ATENDIDO.")

if __name__ == "__main__":
    # Nota: Este bloco não deve ser usado para validação com pytest, 
    # mas é mantido para execução direta se necessário.
    print("Execute este arquivo usando 'pytest performance_test.py' para validação correta.")
    # Para fins de demonstração de execução direta (não recomendado para validação formal):
    # test_performance_under_load() 
    pass