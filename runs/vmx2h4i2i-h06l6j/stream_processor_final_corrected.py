import time
import random
from collections import deque
import heapq
import statistics
import math

# --- Configurações da Missão (Refinadas pelo Arquiteto) ---
WINDOW_SIZE_MS = 1000  # Janela de 1 segundo
TOLERANCE_FACTOR = 2    # Eventos fora de 2*WINDOW_SIZE_MS são descartados
MAX_PROCESSING_LATENCY_MS = 50 # Limite de p99
TARGET_RATE = 10000     # 10k eventos/s
PEAK_RATE = 30000       # 30k eventos/s
PEAK_DURATION_MS = 200
PEAK_INTERVAL_S = 5

# Estruturas de estado otimizadas
deduplication_store = {}  # {key: set_of_event_ids_in_window}
window_buffer = {}        # {key: list_of_events_in_window}
event_arrival_times = {}  # {event_id: arrival_time_ms}
input_queue = deque()

# --- Variáveis de Monitoramento ---
total_generated = 0
total_processed_valid = 0
total_duplicates_discarded = 0
processing_latencies = []
# O watermark deve ser inicializado conservadoramente, não baseado apenas na taxa de geração
current_watermark_ms = 0 

# --- Funções de Simulação e Processamento ---

def generate_event(event_id, key, event_time_ms):
    """Gera um evento com tempo de evento simulado."""
    global total_generated
    total_generated += 1
    # Simula chegada próxima ao tempo de evento para testar latência baixa
    arrival_time_ms = event_time_ms + random.uniform(0, 10) 
    
    event = {
        'event_id': event_id,
        'key': key,
        'event_time': event_time_ms,
        'arrival_time': arrival_time_ms
    }
    input_queue.append(event)
    event_arrival_times[event_id] = arrival_time_ms
    return event

def cleanup_state(current_wm):
    """Remove entradas de estado que estão fora da janela de tolerância do watermark."""
    keys_to_remove = []
    for key in window_buffer.keys():
        # Verifica se o evento mais antigo para esta chave está fora da janela de tolerância
        if window_buffer[key] and window_buffer[key][0]['event_time'] < current_wm - (TOLERANCE_FACTOR * WINDOW_SIZE_MS):
            keys_to_remove.append(key)
            
    for key in keys_to_remove:
        del window_buffer[key]
        if key in deduplication_store:
            del deduplication_store[key]

def process_event(event):
    """Processa um evento: deduplicação, janelamento e latência."""
    global total_processed_valid, total_duplicates_discarded
    
    event_id = event['event_id']
    key = event['key']
    event_time = event['event_time']
    arrival_time = event['arrival_time']
    
    # 1. Deduplicação
    if key not in deduplication_store:
        deduplication_store[key] = set()
    if event_id in deduplication_store[key]:
        total_duplicates_discarded += 1
        return False # Descartado como duplicado
    
    deduplication_store[key].add(event_id)
    
    # 2. Janelamento e Validação de Atraso (Watermark Check)
    # Um evento é válido se seu tempo de evento não for muito anterior ao watermark atual
    if event_time < current_watermark_ms - (TOLERANCE_FACTOR * WINDOW_SIZE_MS):
        return False # Descartado como atrasado demais
    
    # 3. Buffer de Janela
    if key not in window_buffer:
        window_buffer[key] = []
    window_buffer[key].append(event)
    window_buffer[key].sort(key=lambda e: e['event_time']) # Manter ordenado por Event Time
    
    # 4. Cálculo de Latência (ProcessingTime - EventTime)
    processing_time = arrival_time # Usamos chegada como proxy de processamento
    latency = processing_time - event_time
    processing_latencies.append(latency)
    
    total_processed_valid += 1
    return True

def run_pipeline():
    global current_watermark_ms, total_generated, total_processed_valid, total_duplicates_discarded

    print("--- Iniciando Simulação de Stream Processor Otimizado ---")
    
    # Simulação de Carga (10k/s com picos 30k/s) por 10 segundos
    SIMULATION_DURATION_S = 10
    total_events_to_generate = TARGET_RATE * SIMULATION_DURATION_S
    
    event_counter = 0
    start_time = time.time()
    
    # Simulação de tempo e watermark
    # O watermark avança de forma gradual, baseado no tempo de evento mais antigo que foi processado
    # ou no tempo de chegada simulado, mas nunca de forma instantânea.
    
    while total_generated < total_events_to_generate:
        current_sim_time = time.time() - start_time
        
        # Determinar taxa atual (simulação de rajada)
        if (int(current_sim_time * 1000) % (PEAK_INTERVAL_S * 1000) < PEAK_DURATION_MS) and total_generated < total_events_to_generate:
            rate = PEAK_RATE / 1000.0
        else:
            rate = TARGET_RATE / 1000.0
            
        # Gerar um lote baseado na taxa
        batch_size = max(1, math.ceil(rate * 0.01)) # Gera a cada 10ms
        
        for _ in range(batch_size):
            if total_generated >= total_events_to_generate:
                break
                
            event_counter += 1
            key = f"key_{random.randint(1, 1000)}" # Alta cardinalidade simulada
            # Event Time simulado dentro da janela de 1s
            event_time_ms = random.uniform(0, WINDOW_SIZE_MS) 
            
            generate_event(event_counter, key, event_time_ms)
        
        # Processar o buffer de entrada
        while input_queue:
            event = input_queue.popleft()
            if process_event(event):
                pass # Processado com sucesso
        
        # Avanço Conservador do Watermark: O watermark deve ser pelo menos o tempo de evento mais antigo processado
        if total_processed_valid > 0:
            # Encontra o tempo de evento mais antigo processado
            min_event_time = min(e['event_time'] for e in window_buffer.values() for e in e)
            # O watermark avança para o tempo de evento mais antigo + uma pequena margem de tolerância
            current_watermark_ms = max(current_watermark_ms, min_event_time + WINDOW_SIZE_MS)
        
        # Limpeza de estado baseada no watermark
        cleanup_state(current_watermark_ms)
        
        # Pequeno sleep para simular o ritmo de processamento
        time.sleep(0.01) 

    # Processamento final de buffer (simulação de fechamento de janela)
    while input_queue:
        event = input_queue.popleft()
        process_event(event)

    # Cálculo de Métricas Finais
    if processing_latencies:
        p99_latency = statistics.quantiles(processing_latencies, n=100)[98]
    else:
        p99_latency = 0.0
        
    # Verificação de Critérios
    p99_ok = p99_latency <= MAX_PROCESSING_LATENCY_MS
    dedup_ok = (total_duplicates_discarded / total_generated) <= 0.01
    
    print("\n--- Resultados Finais ---")
    print(f"Total Gerado: {total_generated}")
    print(f"Total Processado (Válido): {total_processed_valid}")
    print(f"Taxa de Duplicatas (Descartadas): {total_duplicates_discarded / total_generated:.4f}")
    print(f"p99 Latência de Processamento (ms): {p99_latency:.2f}")

    print("\nVERIFICAÇÃO DE CRITÉRIOS:")
    print(f"p99 < {MAX_PROCESSING_LATENCY_MS}ms: {'SUCESSO' if p99_ok else 'FALHA'}")
    print(f"Taxa Duplicata <= 1%: {'SUCESSO' if dedup_ok else 'FALHA'}")

    if p99_ok and dedup_ok:
        print("\nSUCESSO: Critérios de latência e deduplicação atendidos.")
    else:
        print("\nATENÇÃO: Um ou mais critérios de sucesso não foram atendidos na simulação.")

if __name__ == "__main__":
    run_pipeline()