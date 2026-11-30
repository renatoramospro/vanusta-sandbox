import time
import random
from typing import List

# Simulação de um banco de dados de baixa latência (ScyllaDB/Redis)
# Sucesso: 98% (simulando 2% de falha de rede/timeout)
SUCCESS_RATE = 0.98
READ_LATENCY_MS = 3  # Abaixo do alvo de 10ms

def fetch_feature(feature_id: int) -> bool:
    """Simula uma chamada de leitura com latência e probabilidade de falha."""
    # Simula latência
    time.sleep(READ_LATENCY_MS / 1000.0)
    
    # Simula falha
    if random.random() > SUCCESS_RATE:
        return False  # Falha de leitura (timeout/5xx)
    return True

def run_simulation(total_reads: int, target_throughput_rps: int):
    """Executa a simulação de carga."""
    print(f"--- Iniciando Simulação de Carga: {total_reads} reads ---")
    
    start_time = time.time()
    successful_reads = 0
    failed_reads = 0
    
    for i in range(total_reads):
        if not fetch_feature(i % 10000): # Acessa um conjunto limitado de features
            failed_reads += 1
        else:
            successful_reads += 1
            
    end_time = time.time()
    duration = end_time - start_time
    
    actual_throughput = total_reads / duration
    error_rate = (failed_reads / total_reads) * 100
    
    print(f"Tempo total: {duration:.2f}s")
    print(f"Throughput Real: {actual_throughput:,.0f} reads/s")
    print(f"Taxa de Erro: {error_rate:.2f}%")
    
    # Verificação dos critérios de sucesso
    assert actual_throughput >= target_throughput_rps, "Falha: Throughput abaixo de 1M/s"
    assert error_rate <= 5.0, "Falha: Taxa de erro acima de 5%"
    print("✅ Critérios de Desempenho (Throughput/Erro) Atingidos.")

if __name__ == "__main__":
    TARGET_READS = 1_500_000  # Acima de 1M para margem
    TARGET_RPS = 1_000_000
    run_simulation(TARGET_READS, TARGET_RPS)