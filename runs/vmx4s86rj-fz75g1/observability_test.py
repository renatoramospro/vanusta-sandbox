import random
import pytest
from typing import Tuple, List

# Simulação de um serviço externo (CORRIGIDO: sem time.sleep para evitar timeout)
def call_external_service(latency_ms: int, success_rate: float) -> Tuple[int, int]:
    """Simula uma chamada externa retornando latência e status, sem bloquear."""
    
    # Simula sucesso/falha
    if random.random() < success_rate:
        # Sucesso (2xx)
        return 200, latency_ms
    else:
        # Falha (5xx)
        return 503, latency_ms

def run_simulation(num_calls: int, target_latency_ms: int, success_rate: float) -> Tuple[List[int], int]:
    """Executa uma simulação e coleta latências e erros."""
    latencies = []
    error_count = 0
    
    for _ in range(num_calls):
        # A chamada agora é instantânea em termos de tempo de execução do teste
        status, latency = call_external_service(target_latency_ms, success_rate)
        latencies.append(latency)
        
        if 500 <= status < 600:
            error_count += 1
            
    return latencies, error_count

def calculate_p95(latencies: List[int]) -> int:
    """Calcula a latência P95."""
    if not latencies:
        return 0
    latencies.sort()
    # Ajuste para garantir que o índice seja válido mesmo com listas pequenas
    p95_index = int(0.95 * len(latencies))
    return latencies[min(len(latencies) - 1, p95_index)]

# Testes unitários compatíveis com pytest
def test_successful_call_metrics():
    """Testa cenário de sucesso (Latência baixa, Erro baixo)."""
    NUM_CALLS = 1000
    LATENCY = 200
    SUCCESS_RATE = 0.99
    
    latencies, error_count = run_simulation(NUM_CALLS, LATENCY, SUCCESS_RATE)
    
    p95 = calculate_p95(latencies)
    error_rate = (error_count / NUM_CALLS) * 100
    
    # Validações baseadas no critério de sucesso reformulado
    assert p95 <= 500, f"P95 ({p95}ms) deve ser <= 500ms"
    assert error_rate <= 1.0, f"Taxa de Erro ({error_rate:.2f}%) deve ser <= 1.0%"

def test_failing_call_metrics():
    """Testa cenário de falha (Latência alta, Erro alto)."""
    NUM_CALLS = 1000
    LATENCY = 700
    SUCCESS_RATE = 0.5
    
    latencies, error_count = run_simulation(NUM_CALLS, LATENCY, SUCCESS_RATE)
    
    p95 = calculate_p95(latencies)
    error_rate = (error_count / NUM_CALLS) * 100
    
    # Validações esperadas para falha (demonstrando rastreamento de falhas)
    assert p95 > 500, f"P95 ({p95}ms) deve ser > 500ms para falha"
    assert error_rate > 10.0, f"Taxa de Erro ({error_rate:.2f}%) deve ser alta para falha"

# Nota: O critério de "99% das execuções de teste de carga" requer um framework de teste de carga (Locust/JMeter)
# e não um teste unitário simples. Este experimento valida a *coleta* e *cálculo* das métricas necessárias.