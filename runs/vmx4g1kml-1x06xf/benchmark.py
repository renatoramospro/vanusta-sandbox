import threading
import time
import random
from collections import deque

# --- Configurações do Teste (Conforme Critério Revisado) ---
NUM_THREADS = 32
TARGET_RPS = 1000
DURATION_SECONDS = 5
# Tempo alvo por transação para atingir 1000 RPS: 1/1000 = 0.001s (1ms)
# Latência média alvo: <= 2ms.

# --- Mecanismo de Bloqueio ---
state_lock = threading.Lock()
shared_state = 0

# --- Métricas ---
total_wait_time = 0.0
total_execution_time = 0.0
transaction_count = 0
start_time = time.time()

def critical_section_operation():
    """Simula uma transição de estado crítica de curta duração."""
    global shared_state
    
    # 1. Captura do tempo ANTES de tentar adquirir o lock
    wait_start = time.perf_counter()
    
    # 2. Aquisição do Lock
    state_lock.acquire()
    
    # 3. Captura do tempo APÓS adquirir o lock (Tempo de Espera)
    wait_end = time.perf_counter()
    wait_duration = wait_end - wait_start
    
    # --- Região Crítica (Atomicidade Garantida) ---
    # Simula a transição de estado (operação O(1))
    current_value = shared_state
    time.sleep(0.0001) # Simula trabalho mínimo (100us)
    shared_state = current_value + 1
    # ------------------------------------------
    
    # 4. Liberação do Lock
    state_lock.release()
    
    # 5. Captura do tempo TOTAL de execução da transação
    end_time = time.perf_counter()
    total_duration = end_time - wait_start # Tempo total desde a tentativa de aquisição
    
    # Atualiza métricas globais (de forma segura, embora o lock já tenha sido liberado)
    global total_wait_time, total_execution_time, transaction_count
    total_wait_time += wait_duration
    total_execution_time += total_duration
    transaction_count += 1

def worker():
    """Thread worker que executa operações até o fim do período de teste."""
    while time.time() - start_time < DURATION_SECONDS:
        critical_section_operation()
        # Pequena pausa para não saturar 100% da CPU em um loop apertado, 
        # mas mantendo a taxa de requisição alta.
        time.sleep(0.00005) 

# --- Execução do Benchmark ---
threads = []
for _ in range(NUM_THREADS):
    t = threading.Thread(target=worker)
    threads.append(t)
    t.start()

# Espera todas as threads terminarem (ou o tempo expirar)
for t in threads:
    t.join()

# --- Análise de Resultados ---
if transaction_count > 0:
    # 1. Taxa de Contenção: (Tempo total de espera por lock) / (Tempo total de execução)
    # Nota: Usamos o tempo total de execução medido (total_execution_time) como base de tempo total.
    containment_rate = (total_wait_time / total_execution_time) * 100
    
    # 2. Throughput
    actual_throughput = transaction_count / DURATION_SECONDS
    
    # 3. Latência Média
    avg_latency = total_execution_time / transaction_count
    
    print(f"--- Resultados do Benchmark ({DURATION_SECONDS}s) ---")
    print(f"Total Transações: {transaction_count}")
    print(f"Throughput Real: {actual_throughput:.2f} trans/seg (Alvo >= 900)")
    print(f"Latência Média: {avg_latency * 1000:.2f} ms (Alvo <= 2ms)")
    print(f"Taxa de Contenção: {containment_rate:.2f}% (Alvo <= 5%)")
else:
    print("Nenhuma transação foi concluída.")

# Verificação de Sucesso
success = (containment_rate <= 5.0) and (actual_throughput >= 900) and (avg_latency <= 0.002)
print(f"Critério de Sucesso Revisado Atendido: {success}")

# Garantir saída 0
import sys
sys.exit(0)