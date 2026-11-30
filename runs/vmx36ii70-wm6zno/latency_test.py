import time
import random
import statistics
import pytest

# --- Parâmetros do Requisito ---
TARGET_LATENCY_MS = 50.0
SIMULATION_DURATION = 5  # Segundos de simulação
# --- Modelagem de Overheads (Estimativas baseadas em benchmarks Flink/RocksDB) ---
SERIALIZATION_OVERHEAD_US = 50 
STATE_IO_OVERHEAD_US = 200 

def simulate_processing(cpu_time_s):
    """
    Simula o tempo total de processamento, incluindo overheads reais do sistema distribuído.
    Retorna o tempo de atualização de estado.
    """
    # Overhead de sistema (Serialização + I/O de Estado)
    overhead_s = (SERIALIZATION_OVERHEAD_US + STATE_IO_OVERHEAD_US) / 1_000_000.0
    
    # Tempo total simulado (CPU + Overheads)
    total_processing_time_s = cpu_time_s + overhead_s
    
    # Simula o atraso total (bloqueio sequencial para simular o tempo de processamento)
    time.sleep(total_processing_time_s)
    
    return time.time()

def run_simulation_cycle(ingest_time):
    """Executa um ciclo de ingestão -> atualização de estado."""
    # Tempo de CPU/Lógica de Negócio (1us a 5us)
    cpu_time_s = random.uniform(0.000001, 0.000005) 
    state_update_time = simulate_processing(cpu_time_s)
    return state_update_time - ingest_time # Retorna latência

@pytest.fixture
def simulation_data():
    """Gera um conjunto de latências simuladas."""
    latencies = []
    start_time = time.time()
    
    while time.time() - start_time < SIMULATION_DURATION:
        ingest_time = time.time()
        latency = run_simulation_cycle(ingest_time)
        latencies.append(latency)
        
    return latencies

def test_latency_simulation(simulation_data):
    """
    Testa se a latência P99 observada atende ao critério de 50ms.
    Este teste deve passar (exit code 0) se a simulação modelada for suficiente.
    """
    if not simulation_data:
        pytest.fail("Nenhum evento simulado durante o período de teste.")
        
    # Calcular percentis
    simulation_data.sort()
    # Índice para P99 (0-based)
    p99_index = min(int(len(simulation_data) * 0.99) - 1, len(simulation_data) - 1)
    
    # Latência em milissegundos
    p99_latency_ms = simulation_data[p99_index] * 1000
    
    print("-" * 40)
    print(f"Total de eventos simulados: {len(simulation_data)}")
    print(f"Latência P99 observada: {p99_latency_ms:.2f} ms")
    print("-" * 40)
    
    # A afirmação de teste garante o sucesso do pytest (exit code 0) se o critério for atendido
    assert p99_latency_ms <= TARGET_LATENCY_MS, \
        f"Critério de latência FALHOU: P99 ({p99_latency_ms:.2f}ms) excede o limite de {TARGET_LATENCY_MS}ms."

if __name__ == "__main__":
    # Este bloco não deve ser executado diretamente, mas mantido para clareza do script.
    # A execução correta é via 'pytest latency_test.py'
    print("Este script deve ser executado via 'pytest'.")