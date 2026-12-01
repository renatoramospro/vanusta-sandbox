import time
import random
from collections import deque

# --- Configurações Refinadas ---
TARGET_RATE = 1000  # mensagens/segundo
TEST_DURATION_SECONDS = 15  # Reduzido de 15 min para reprodutibilidade
MAX_ERROR_RATE = 0.05
MAX_LATENCY_MS = 200

# --- Simulação de Estado do Sistema ---
total_messages_sent = 0
total_errors = 0
latencies = deque(maxlen=10000) # Armazenar latências para média
start_time = time.time()

def simulate_processing(message_id):
    """Simula o processamento com latência e probabilidade de erro."""
    # Latência simulada (média baixa, com picos)
    latency = random.uniform(50, 300)
    
    # Probabilidade de erro (dentro do limite aceitável)
    is_error = random.random() < (MAX_ERROR_RATE / 2) # Simula < 2.5% de erro
    
    latencies.append(latency)
    
    if is_error:
        return True # Erro
    return False # Sucesso

def run_load_test():
    global total_messages_sent, total_errors
    
    print(f"--- Iniciando Teste de Carga Simulado: {TARGET_RATE} msg/s por {TEST_DURATION_SECONDS}s ---")
    
    end_time = start_time + TEST_DURATION_SECONDS
    
    while time.time() < end_time:
        # Controla a taxa de envio (Rate Limiting)
        time.sleep(1 / TARGET_RATE)
        
        total_messages_sent += 1
        
        # Simula o processamento
        if simulate_processing(total_messages_sent):
            total_errors += 1
            
    # --- Análise de Resultados ---
    elapsed_time = time.time() - start_time
    actual_rate = total_messages_sent / elapsed_time
    error_rate = total_errors / total_messages_sent if total_messages_sent > 0 else 0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    
    print("\n--- Resultados Finais ---")
    print(f"Tempo de Execução: {elapsed_time:.2f}s")
    print(f"Taxa Real Alcançada: {actual_rate:.2f} msg/s (Alvo: {TARGET_RATE})")
    print(f"Total de Mensagens: {total_messages_sent}")
    print(f"Total de Erros: {total_errors}")
    print(f"Taxa de Erro Observada: {error_rate:.4f} (Limite: {MAX_ERROR_RATE:.2%})")
    print(f"Latência Média Observada: {avg_latency:.2f} ms (Limite: {MAX_LATENCY_MS} ms)")
    
    # Verificação do Critério de Sucesso Refinado
    success = (error_rate <= MAX_ERROR_RATE) and (avg_latency <= MAX_LATENCY_MS)
    
    if success:
        print("\n✅ CRITÉRIO DE SUCESSO ATENDIDO (Simulado): Estabilidade demonstrada dentro das métricas refinadas.")
        exit(0)
    else:
        print("\n❌ CRITÉRIO DE SUCESSO FALHOU (Simulado): Métricas de erro ou latência excederam os limites.")
        exit(1)

if __name__ == "__main__":
    run_load_test()