import time
import random

# Simulação de um serviço externo
def call_external_service(latency_ms: int, success_rate: float) -> tuple[int, float]:
    """Simula uma chamada externa com latência e probabilidade de sucesso."""
    # Simula latência
    time.sleep(latency_ms / 1000.0)
    
    # Simula sucesso/falha
    if random.random() < success_rate:
        # Sucesso (2xx)
        return 200, latency_ms
    else:
        # Falha (5xx)
        return 503, latency_ms

def run_load_test(num_calls: int, target_latency_ms: int, success_rate: float):
    """Executa um teste de carga simulado e coleta métricas."""
    latencies = []
    error_count = 0
    
    print(f"--- Iniciando Teste de Carga ({num_calls} chamadas) ---")
    
    for _ in range(num_calls):
        status, latency = call_external_service(target_latency_ms, success_rate)
        latencies.append(latency)
        
        if 500 <= status < 600:
            error_count += 1
            
    # Cálculo de métricas
    latencies.sort()
    p95_index = int(0.95 * num_calls) - 1
    p95_latency = latencies[max(0, p95_index)]
    
    error_rate = (error_count / num_calls) * 100
    
    print(f"Latência P95: {p95_latency}ms")
    print(f"Taxa de Erro: {error_rate:.2f}%")
    
    # Verificação do critério de latência (simplificado para este teste unitário)
    if p95_latency <= 500:
        print("✅ Critério de Latência P95 (<= 500ms) ATENDIDO.")
    else:
        print("❌ Critério de Latência P95 (<= 500ms) FALHOU.")

if __name__ == "__main__":
    # Teste 1: Sucesso (Latência baixa, Erro baixo) - Deve passar
    run_load_test(num_calls=1000, target_latency_ms=200, success_rate=0.99)
    
    print("\n" + "="*50 + "\n")
    
    # Teste 2: Falha (Latência alta, Erro alto) - Deve falhar os critérios
    run_load_test(num_calls=1000, target_latency_ms=700, success_rate=0.5)