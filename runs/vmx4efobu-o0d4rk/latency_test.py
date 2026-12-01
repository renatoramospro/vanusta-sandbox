import time
import random
from typing import List, Dict

# Limites revisados do critério de sucesso
P95_LIMIT_MS = 20
P99_LIMIT_MS = 35
NUM_TRANSACTIONS = 100

def simulate_processing(base_latency_ms: int) -> float:
    """Simula o tempo de processamento com variação gaussiana."""
    # Latência base + ruído aleatório (simulando rede/carga)
    latency_ms = base_latency_ms + random.gauss(0, 3)
    return max(1.0, latency_ms) # Latência mínima de 1ms

def run_simulation() -> List[float]:
    """Executa múltiplas transações e retorna os tempos de latência total."""
    latencies: List[float] = []
    
    # Simulação de latências médias variadas para testar robustez
    # A maioria deve estar abaixo dos limites, mas alguns outliers devem existir.
    base_latencies = [10, 12, 15, 18, 25] 
    
    for i in range(NUM_TRANSACTIONS):
        # Escolhe uma base de latência para simular diferentes cenários
        base = random.choice(base_latencies)
        
        # Simula o tempo total ponta-a-ponta
        total_latency = simulate_processing(base)
        latencies.append(total_latency)
        
        # Simulação de correlação: cada transação tem um trace_id único
        trace_id = f"trace_{i:03d}"
        # Em um sistema real, o trace_id seria propagado do produtor ao consumidor
        # print(f"Transaction {i} processed with Trace ID: {trace_id} in {total_latency:.2f}ms")
        
    return latencies

def calculate_percentile(data: List[float], percentile: float) -> float:
    """Calcula o percentil de uma lista de dados."""
    if not data:
        return 0.0
    data_sorted = sorted(data)
    # Fórmula de interpolação linear (método comum)
    k = (len(data_sorted) - 1) * (percentile / 100.0)
    f = int(k)
    c = k - f
    if f + 1 < len(data_sorted):
        return data_sorted[f] + c * (data_sorted[f+1] - data_sorted[f])
    return data_sorted[f]

def main():
    print("--- Iniciando Simulação de Latência Ponta-a-Ponta Vanusta ---")
    latencies = run_simulation()
    
    p95 = calculate_percentile(latencies, 95)
    p99 = calculate_percentile(latencies, 99)
    mean_latency = sum(latencies) / len(latencies)
    
    print(f"Total de transações monitoradas: {len(latencies)}")
    print(f"Latência Média: {mean_latency:.2f} ms")
    print(f"Latência P95: {p95:.2f} ms (Limite: {P95_LIMIT_MS} ms)")
    print(f"Latência P99: {p99:.2f} ms (Limite: {P99_LIMIT_MS} ms)")
    
    # Verificação do critério de sucesso revisado
    p95_ok = p95 <= P95_LIMIT_MS
    p99_ok = p99 <= P99_LIMIT_MS
    
    print("\n--- Verificação do Critério de Sucesso Revisado ---")
    print(f"P95 OK: {p95_ok}")
    print(f"P99 OK: {p99_ok}")
    
    # Ataque ao equívoco comum: Média vs Percentil
    # Se usássemos apenas a média, poderíamos ter um resultado falso positivo.
    # Exemplo de falha do equívoco: Se a média fosse 15ms, mas o p99 fosse 100ms,
    # a média seria enganosa. O experimento demonstra que P99 é a métrica correta para SLA.
    
    if p95_ok and p99_ok:
        print("\n✅ Critério de Sucesso Revisado Atingido.")
        return 0
    else:
        print("\n❌ Critério de Sucesso Revisado NÃO Atingido. Investigar outliers.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)