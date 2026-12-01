import time
import threading
import random
from collections import deque

# --- Simulações de Componentes ---

# Simula o Message Broker (FIFO, mas sem garantia de ordem global entre serviços)
MESSAGE_BROKER = deque()

# Estado dos serviços
SERVICE_STATES = {
    "A": {"status": "INITIAL", "data": 0},
    "B": {"status": "INITIAL", "data": 0},
    "C": {"status": "INITIAL", "data": 0}
}

# Registro de eventos processados para garantir idempotência
PROCESSED_EVENTS = set()

# --- Lógica de Serviço A (Publisher via Outbox Simulado) ---
def service_a_trigger(event_id, initial_value):
    print(f"[A] Iniciando transação com Event ID: {event_id}")
    # Simula atomicidade: DB update + Outbox insert
    SERVICE_STATES["A"]["status"] = "PROCESSING"
    SERVICE_STATES["A"]["data"] = initial_value
    
    # Simula a inserção no Outbox
    event = {"id": event_id, "type": "ORDER_CREATED", "payload": initial_value}
    MESSAGE_BROKER.append(event)
    print(f"[A] Transação concluída. Evento {event_id} enviado ao Broker.")
    return event_id

# --- Lógica de Serviço B e C (Subscriber com Idempotência) ---
def service_b_c_subscriber(service_name, event):
    event_id = event["id"]
    
    # 1. Verificação de Idempotência (Contraexemplo de falha)
    if event_id in PROCESSED_EVENTS:
        print(f"[{service_name}] Aviso: Evento {event_id} já processado. IGNORANDO (Idempotência OK).")
        return

    # Simula latência de rede/processamento
    time.sleep(random.uniform(0.01, 0.1)) 
    
    # 2. Aplicação de Estado
    current_data = SERVICE_STATES[service_name]["data"]
    new_data = current_data + event["payload"]
    
    SERVICE_STATES[service_name]["data"] = new_data
    SERVICE_STATES[service_name]["status"] = "CONSISTENT"
    
    # 3. Registro de Processamento
    PROCESSED_EVENTS.add(event_id)
    print(f"[{service_name}] Estado atualizado para {new_data}. Evento {event_id} processado.")

# --- Loop do Broker/Relay ---
def broker_relay():
    start_time = time.time()
    while MESSAGE_BROKER:
        event = MESSAGE_BROKER.popleft()
        
        # Distribuição para B e C
        service_b_c_subscriber("B", event)
        service_b_c_subscriber("C", event)
        
    end_time = time.time()
    return end_time - start_time

# --- Execução Principal e Verificação ---
def run_experiment():
    EVENT_ID = "TXN-12345"
    INITIAL_VALUE = 10
    MAX_TIME = 5.0

    # 1. Disparo do Evento (Serviço A)
    service_a_trigger(EVENT_ID, INITIAL_VALUE)
    
    # 2. Processamento pelo Broker (B e C)
    convergence_time = broker_relay()
    
    # 3. Verificação de Convergência e Idempotência
    
    # Verificação de Convergência de Estado
    final_data = SERVICE_STATES["A"]["data"]
    if SERVICE_STATES["B"]["data"] != final_data or SERVICE_STATES["C"]["data"] != final_data:
        print(f"\n[FALHA DE CONVERGÊNCIA] Estados finais: A={final_data}, B={SERVICE_STATES['B']['data']}, C={SERVICE_STATES['C']['data']}")
        return False
    
    # Verificação de Tempo
    if convergence_time > MAX_TIME:
        print(f"\n[FALHA DE TEMPO] Convergência levou {convergence_time:.3f}s, excedendo o limite de {MAX_TIME}s.")
        return False
        
    # Verificação de Idempotência (Simulando re-entrega)
    print("\n--- Testando Idempotência (Re-entrega do mesmo evento) ---")
    # Re-enfileirando o evento original
    MESSAGE_BROKER.append({"id": EVENT_ID, "type": "ORDER_CREATED", "payload": INITIAL_VALUE})
    
    # Processando novamente
    broker_relay()
    
    # Se o estado não mudou após a re-entrega, a idempotência funcionou
    if SERVICE_STATES["B"]["data"] == final_data and len(PROCESSED_EVENTS) == 1:
        print("[SUCESSO] Idempotência validada: Estado não foi alterado após re-entrega.")
    else:
        print("[FALHA] Idempotência falhou: Estado foi alterado ou contagem de eventos incorreta.")
        return False

    print("\n=====================================================")
    print("✅ CRITÉRIO DE SUCESSO ATENDIDO: Convergência em tempo e idempotência garantida.")
    print(f"Tempo total de convergência: {convergence_time:.3f}s")
    print(f"Estado Final Consistente: A={SERVICE_STATES['A']['data']}, B={SERVICE_STATES['B']['data']}, C={SERVICE_STATES['C']['data']}")
    print("=====================================================")
    return True

if __name__ == "__main__":
    run_experiment()