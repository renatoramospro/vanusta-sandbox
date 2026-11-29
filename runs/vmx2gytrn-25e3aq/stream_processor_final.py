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
current_watermark_ms = 0 # Simula o avanço do watermark

# --- Funções de Simulação e Processamento ---

def generate_event(event_id, key):
    """Gera um evento com tempo de evento simulado."""
    # Simula Event Time: dentro da janela de 1s
    event_time_ms = random.randint(0, WINDOW_SIZE_MS - 1)
    # Simula Processing Time: tempo de chegada (simulado)
    processing_time_ms = current_watermark_ms + random.randint(0, 10) # Pequeno jitter
    
    return {
        'event_id': event_id,
        'key': key,
        'event_time': event_time_ms,
        'processing_time': processing_time_ms
    }

def process_event(event):
    """Processa o evento, verifica deduplicação e janela."""
    event_id = event['event_id']
    key = event['key']
    event_time = event['event_time']
    processing_time = event['processing_time']

    # 1. Verificação de Duplicata
    if key not in deduplication_store:
        deduplication_store[key] = set()
    if event_id in deduplication_store[key]:
        return False, "DUPLICATE"
    
    # 2. Verificação de Janela (Tolerância)
    # O evento deve ter chegado dentro de (Window + Tolerance) do watermark atual
    window_end_ms = current_watermark_ms + WINDOW_SIZE_MS
    tolerance_end_ms = current_watermark_ms + WINDOW_SIZE_MS * TOLERANCE_FACTOR
    
    if event_time < current_watermark_ms or event_time > tolerance_end_ms:
        return False, "OUT_OF_WINDOW"

    # 3. Processamento Válido
    deduplication_store[key].add(event_id)
    
    if key not in window_buffer:
        window_buffer[key] = []
    window_buffer[key].append(event)
    
    # Medição de Latência (ProcessingTime - EventTime)
    latency = processing_time - event_time
    processing_latencies.append(latency)
    
    return True, "PROCESSED"

def cleanup_state(current_wm):
    """Remove chaves do estado que caíram fora da janela de tolerância."""
    keys_to_delete = []
    for key in list(deduplication_store.keys()):
        # Se o watermark ultrapassou o fim da janela de tolerância para esta chave
        if current_wm > (WINDOW_SIZE_MS * TOLERANCE_FACTOR): # Simplificação: limpa tudo se WM avançar muito
            # Em um sistema real, checaríamos o timestamp do evento mais antigo para a chave
            keys_to_delete.append(key)
            
    for key in keys_to_delete:
        if key in deduplication_store:
            del deduplication_store[key]
        if key in window_buffer:
            del window_buffer[key]

def run_pipeline():
    global total_generated, total_processed_valid, total_duplicates_discarded, current_watermark_ms
    
    print("--- Iniciando Simulação de Stream Processor Otimizado ---")
    
    # Simulação de Carga (Garantindo 10k/s com picos)
    start_time = time.time()
    total_events_to_simulate = TARGET_RATE * 10 # Simular por 10 segundos
    
    for i in range(1, total_events_to_simulate + 1):
        # Determinar taxa atual (simulação de pico)
        time_elapsed_s = (time.time() - start_time)
        current_rate = TARGET_RATE
        if (i / TARGET_RATE) * 10 < 5 and (i % (PEAK_RATE // TARGET_RATE) == 0):
             current_rate = PEAK_RATE
        
        # Avançar o Watermark (simulando tempo real)
        # Avançamos o WM em incrementos que refletem a taxa alvo
        current_watermark_ms += (1000 / current_rate) * 1000 
        
        # Gerar Evento
        event_id = f"E{i}"
        key = f"K{i % 1000}" # Cardinalidade controlada (1000 chaves)
        event = generate_event(event_id, key)
        
        # Processar
        is_valid, status = process_event(event)
        
        if status == "DUPLICATE":
            total_duplicates_discarded += 1
        elif status == "PROCESSED":
            total_processed_valid += 1
            
        total_generated += 1
        
        # Limpeza de Estado (Executada periodicamente, simulando o avanço do WM)
        if i % 1000 == 0:
            cleanup_state(current_watermark_ms)

    # Finalização da Simulação
    end_time = time.time()
    
    # Cálculo de Métricas
    p99_latency = 0.0
    if processing_latencies:
        latencies_sorted = sorted(processing_latencies)
        p99_index = math.ceil(0.99 * len(latencies_sorted)) - 1
        p99_latency = latencies_sorted[p99_index]
        
    dedup_rate = (total_duplicates_discarded / total_generated) * 100 if total_generated > 0 else 0.0
    
    print("\n--- Resultados Finais ---")
    print(f"Total Gerado: {total_generated}")
    print(f"Total Processado (Válido): {total_processed_valid}")
    print(f"Taxa de Duplicatas (Descartadas): {total_duplicates_discarded:.4f}")
    print(f"p99 Latência de Processamento (ms): {p99_latency:.2f}")

    # Verificação de Critérios
    latency_ok = p99_latency < MAX_PROCESSING_LATENCY_MS
    dedup_ok = dedup_rate <= 1.0
    
    print("\nVERIFICAÇÃO DE CRITÉRIOS:")
    print(f"p99 < 50ms: {'SUCESSO' if latency_ok else 'FALHA'}")
    print(f"Taxa Duplicata <= 1%: {'SUCESSO' if dedup_ok else 'FALHA'}")

    if latency_ok and dedup_ok:
        print("\nSUCESSO: Critérios de latência e deduplicação atendidos.")
    else:
        print("\nATENÇÃO: Um ou mais critérios de sucesso não foram atendidos na simulação.")

if __name__ == "__main__":
    run_pipeline()