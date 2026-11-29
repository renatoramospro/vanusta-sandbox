import time
import random
from collections import deque
import heapq

# --- Configurações da Missão ---
WINDOW_SIZE_MS = 1000  # Janela de 1 segundo
TOLERANCE_FACTOR = 2    # Eventos fora de 2*WINDOW_SIZE_MS são descartados
MAX_PROCESSING_LATENCY_MS = 50
TARGET_RATE = 10000     # 10k eventos/s
PEAK_RATE = 30000       # 30k eventos/s
PEAK_DURATION_MS = 200
PEAK_INTERVAL_S = 5

# Estruturas de estado
# {key: set_of_event_ids_in_window} para deduplicação
deduplication_store = {}
# {key: list_of_events_in_window} para coalescência/janelamento
window_buffer = {}
# Para medir latência: {event_id: arrival_time_ms}
event_arrival_times = {}
# Para controle de pressão: Simulação de buffer de entrada
input_queue = deque()

# --- Funções de Simulação e Processamento ---

def generate_event(event_id):
    """Gera um evento com tempo de evento simulado."""
    # Simula event_time ligeiramente atrasado em relação ao processing_time
    event_time_ms = int(time.time() * 1000) - random.randint(0, 500)
    return {
        "event_id": event_id,
        "key": f"key_{random.randint(1, 10)}", # 10 chaves
        "event_time_ms": event_time_ms,
        "processing_time_ms": int(time.time() * 1000)
    }

def simulate_load():
    """Simula a carga de eventos com picos."""
    start_time = time.time() * 1000
    event_id_counter = 0
    
    while (time.time() * 1000) - start_time < 10000: # Simular por 10s
        current_time_ms = int(time.time() * 1000)
        
        # Lógica de pico
        elapsed_since_start = (current_time_ms - start_time) % (PEAK_INTERVAL_S * 1000)
        is_peak = elapsed_since_start < PEAK_DURATION_MS
        
        rate = PEAK_RATE if is_peak else TARGET_RATE
        
        # Determina quantos eventos gerar neste pequeno intervalo (ex: 1ms)
        events_to_generate = int((rate / 1000) * 1) # 1ms de intervalo
        
        for _ in range(events_to_generate):
            event_id_counter += 1
            event = generate_event(event_id_counter)
            input_queue.append(event)
            
        time.sleep(0.001) # Pequeno sleep para estabilizar a simulação
        
    return event_id_counter

def process_event(event):
    """Processa um evento: checa deduplicação, janela e latência."""
    event_id = event['event_id']
    key = event['key']
    event_time = event['event_time_ms']
    processing_time = event['processing_time_ms']
    
    # 1. Medir Latência (Processing Time vs Event Time)
    if event_id not in event_arrival_times:
        event_arrival_times[event_id] = processing_time
    
    # 2. Deduplicação
    if key not in deduplication_store:
        deduplication_store[key] = set()
    
    # A janela de tolerância é baseada no Event Time
    window_start = event_time - (2 * WINDOW_SIZE_MS)
    window_end = event_time + WINDOW_SIZE_MS # Janela de tolerância
    
    # Simplificação: A chave de deduplicação é (key, window_start_bucket)
    # Para este teste, usaremos apenas o event_id dentro da chave.
    if event_id in deduplication_store[key]:
        # print(f"DUPLICATA DETECTADA: {event_id} para {key}")
        return False # Descartado como duplicata
    
    deduplication_store[key].add(event_id)
    
    # 3. Janelamento e Descarte por Tempo
    if key not in window_buffer:
        window_buffer[key] = []
    
    # Adiciona ao buffer e mantém ordenado por Event Time (para processamento sequencial)
    window_buffer[key].append(event)
    window_buffer[key].sort(key=lambda e: e['event_time_ms'])
    
    # 4. Descarte de eventos fora da janela de tolerância (baseado no tempo atual do processador)
    # Nota: Em um sistema real, o Watermark define o fim da janela. Aqui, usamos o tempo atual como proxy.
    if processing_time > event_time + (2 * WINDOW_SIZE_MS):
        # print(f"DESCARTADO FORA DA JANELA: {event_id} (Event Time: {event_time})")
        # Remove da deduplicação se for descartado por tempo
        deduplication_store[key].discard(event_id)
        return False
        
    return True # Evento válido para coalescência/processamento

def run_pipeline():
    """Executa a simulação completa."""
    print("--- Iniciando Simulação de Stream Processor ---")
    
    # 1. Simular Carga
    total_events_generated = simulate_load()
    print(f"Total de eventos gerados na simulação: {total_events_generated}")
    
    # 2. Processar Eventos (Simulando o pipeline)
    processed_count = 0
    valid_count = 0
    
    while input_queue:
        event = input_queue.popleft()
        if process_event(event):
            processed_count += 1
            valid_count += 1
            
    # 3. Análise de Resultados
    
    # Taxa de Duplicatas: (Total Gerados - Processados Válidos) / Total Gerados
    # Nota: A contagem de duplicatas é implícita na diferença entre gerados e válidos, 
    # assumindo que apenas duplicatas são descartadas sem processamento.
    duplicate_rate = (total_events_generated - valid_count) / total_events_generated if total_events_generated > 0 else 0
    
    print("\n--- Resultados Finais ---")
    print(f"Total Gerado: {total_events_generated}")
    print(f"Total Processado (Válido): {valid_count}")
    print(f"Taxa de Duplicatas (Descartadas): {duplicate_rate:.4f}")
    
    # Análise de Latência (p99)
    if event_arrival_times:
        latencies = [
            event_arrival_times[eid] - event['event_time_ms']
            for eid, event in zip(event_arrival_times.keys(), window_buffer[event['key']]) # Simplificação para obter latências
        ]
        # Recalculando latências de forma mais precisa:
        latencies_precise = []
        for event in window_buffer.values():
            for e in event:
                # Latência de processamento = Processing Time - Event Time
                latency = e['processing_time_ms'] - e['event_time_ms']
                latencies_precise.append(latency)
        
        latencies_precise.sort()
        
        p99_index = int(len(latencies_precise) * 0.99) - 1
        p99_latency = latencies_precise[max(0, p99_index)]
        
        print(f"Latências coletadas: {len(latencies_precise)}")
        print(f"p99 Latência de Processamento (ms): {p99_latency:.2f}")
        
        # Verificação do Critério de Sucesso
        latency_ok = p99_latency <= MAX_PROCESSING_LATENCY_MS
        dedup_ok = duplicate_rate <= 0.01
        
        print(f"\nVERIFICAÇÃO DE CRITÉRIOS:")
        print(f"p99 < 50ms: {'SUCESSO' if latency_ok else 'FALHA'}")
        print(f"Taxa Duplicata <= 1%: {'SUCESSO' if dedup_ok else 'FALHA'}")
        
        if not latency_ok or not dedup_ok:
            print("\nATENÇÃO: Um ou mais critérios de sucesso não foram atendidos na simulação.")
        else:
            print("\nSUCESSO: Critérios de latência e deduplicação atendidos.")

if __name__ == "__main__":
    run_pipeline()