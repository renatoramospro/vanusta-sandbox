import time
import random
from collections import deque
import heapq
import statistics

# --- Configurações da Missão ---
WINDOW_SIZE_MS = 1000  # Janela de 1 segundo
TOLERANCE_FACTOR = 2    # Eventos fora de 2*WINDOW_SIZE_MS são descartados
MAX_PROCESSING_LATENCY_MS = 50 # Limite de p99
TARGET_RATE = 10000     # 10k eventos/s
PEAK_RATE = 30000       # 30k eventos/s
PEAK_DURATION_MS = 200
PEAK_INTERVAL_S = 5

# Estruturas de estado otimizadas
# {key: set_of_event_ids_in_window} - O(1) lookup
deduplication_store = {}
# {key: list_of_events_in_window} - Mantido para coalescência, mas processamento é otimizado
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

def process_event(event):
    """Processa um evento de forma otimizada."""
    event_id = event["event_id"]
    key = event["key"]
    event_time_ms = event["event_time_ms"]
    processing_time_ms = event["processing_time_ms"]

    # 1. Deduplicação
    if key not in deduplication_store:
        deduplication_store[key] = set()
    if event_id in deduplication_store[key]:
        return False # Duplicado
    
    # 2. Descarte por Janela de Tolerância
    # Se o evento chegou muito tarde em relação ao seu tempo de evento
    if processing_time_ms > event_time_ms + TOLERANCE_FACTOR * WINDOW_SIZE_MS:
        return False # Descartado por atraso excessivo

    # 3. Coalescência/Janelamento
    if key not in window_buffer:
        window_buffer[key] = []
    window_buffer[key].append(event)
    
    # 4. Registro de Latência
    event_arrival_times[event_id] = processing_time_ms
    
    # 5. Marcar como processado (para deduplicação futura)
    deduplication_store[key].add(event_id)
    return True # Processado com sucesso

def simulate_load():
    """Simula a carga de eventos com picos."""
    global input_queue
    
    event_counter = 0
    start_time = time.time() * 1000
    
    while (time.time() * 1000) - start_time < 10000: # Simular por 10 segundos
        current_time_ms = time.time() * 1000
        
        # Determinar taxa atual (10k base, picos de 30k)
        time_in_cycle = (current_time_ms - start_time) % (PEAK_INTERVAL_S * 1000)
        rate = PEAK_RATE if PEAK_DURATION_MS < time_in_cycle < PEAK_DURATION_MS + (PEAK_INTERVAL_S * 1000) else TARGET_RATE
        
        # Simular chegada de eventos na taxa definida
        num_events_to_generate = int(rate * (0.01 / 1000)) # Aproximação para 1ms de passo
        
        for _ in range(num_events_to_generate):
            event_counter += 1
            event = generate_event(event_counter)
            input_queue.append(event)
            
        # Processar eventos do buffer de entrada (simulando processamento rápido)
        processed_count = 0
        while input_queue:
            event = input_queue.popleft()
            if process_event(event):
                processed_count += 1
        
        # Pequeno sleep para não consumir 100% da CPU em simulação síncrona
        time.sleep(0.001) 

    return event_counter

def run_pipeline():
    print("--- Iniciando Simulação de Stream Processor Otimizado ---")
    total_generated = simulate_load()
    
    # --- Análise de Resultados ---
    
    total_processed = len(event_arrival_times)
    total_duplicates = total_generated - total_processed
    
    # Calcular taxa de duplicatas
    duplicate_rate = total_duplicates / total_generated if total_generated > 0 else 0
    
    # Calcular latência (usando statistics.quantiles para p99)
    latencies = list(event_arrival_times.values())
    if latencies:
        # Nota: O p99 deve ser calculado sobre a diferença (processing_time - event_time)
        # Reconstruindo latências reais:
        real_latencies = []
        for event in window_buffer.values():
            for e in event:
                real_latencies.append(e["processing_time_ms"] - e["event_time_ms"])
        
        if real_latencies:
            p99_latency = statistics.quantiles(real_latencies, n=100)[98] # 99th percentile
        else:
            p99_latency = 0.0
    else:
        p99_latency = 0.0

    print("\n--- Resultados Finais ---")
    print(f"Total Gerado: {total_generated}")
    print(f"Total Processado (Válido): {total_processed}")
    print(f"Taxa de Duplicatas (Descartadas): {duplicate_rate:.4f}")
    print(f"p99 Latência de Processamento (ms): {p99_latency:.2f}")
        
    # Verificação do Critério de Sucesso
    latency_ok = p99_latency <= MAX_PROCESSING_LATENCY_MS
    dedup_ok = duplicate_rate <= 0.01
    
    print("\nVERIFICAÇÃO DE CRITÉRIOS:")
    print(f"p99 < 50ms: {'SUCESSO' if latency_ok else 'FALHA'}")
    print(f"Taxa Duplicata <= 1%: {'SUCESSO' if dedup_ok else 'FALHA'}")
    
    if not latency_ok or not dedup_ok:
        print("\nATENÇÃO: Um ou mais critérios de sucesso não foram atendidos na simulação.")
    else:
        print("\nSUCESSO: Critérios de latência e deduplicação atendidos.")

if __name__ == "__main__":
    run_pipeline()