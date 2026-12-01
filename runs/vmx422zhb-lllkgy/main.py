import time
import threading
import random
from collections import deque
import logging

# Configuração de logging para rastreamento de tempo e estado
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# --- Simulações de Componentes ---
MESSAGE_BROKER = deque()
SERVICE_STATES = {
    "A": {"status": "INITIAL", "data": 0, "last_update": 0.0},
    "B": {"status": "INITIAL", "data": 0, "last_update": 0.0},
    "C": {"status": "INITIAL", "data": 0, "last_update": 0.0}
}
PROCESSED_EVENTS = set()
CONVERGENCE_START_TIME = 0.0
CONVERGENCE_END_TIME = 0.0
MAX_RETRIES = 3

# --- Lógica de Serviço A (Publisher via Outbox Simulado) ---
def service_a_trigger(event_id, initial_value):
    global CONVERGENCE_START_TIME
    CONVERGENCE_START_TIME = time.time()
    logging.info(f"[A] Iniciando transação com Event ID: {event_id}")
    
    SERVICE_STATES["A"]["status"] = "PROCESSING"
    SERVICE_STATES["A"]["data"] = initial_value
    SERVICE_STATES["A"]["last_update"] = CONVERGENCE_START_TIME
    
    event = {"id": event_id, "type": "ORDER_CREATED", "payload": initial_value}
    MESSAGE_BROKER.append(event)
    logging.info(f"[A] Transação concluída. Evento {event_id} enviado ao Broker.")
    return event_id

# --- Lógica de Serviço B e C (Subscriber com Idempotência e Retry) ---
def process_event_logic(service_name, event):
    event_id = event["id"]
    payload = event["payload"]
    
    if event_id in PROCESSED_EVENTS:
        logging.warning(f"[{service_name}] Evento {event_id} já processado. IGNORANDO (Idempotência OK).")
        return True # Sucesso idempotente
    
    # Simulação de falha de entrega (apenas para Serviço C na primeira tentativa)
    if service_name == "C" and not hasattr(service_name, 'retry_count') or getattr(service_name, 'retry_count') == 0:
        logging.error(f"[{service_name}] FALHA SIMULADA na primeira tentativa de processamento.")
        # Não atualiza estado, retorna False para indicar falha de entrega
        return False
    
    # Processamento de sucesso
    current_data = SERVICE_STATES[service_name]["data"]
    new_data = current_data + payload
    
    SERVICE_STATES[service_name]["data"] = new_data
    SERVICE_STATES[service_name]["last_update"] = time.time()
    PROCESSED_EVENTS.add(event_id)
    
    logging.info(f"[{service_name}] Estado atualizado para {new_data}. Evento {event_id} processado.")
    return True

def subscriber_worker(service_name):
    # Inicializa contador de retry para simulação de falha
    setattr(service_name, 'retry_count', 0) 
    
    while True:
        if not MESSAGE_BROKER:
            time.sleep(0.1)
            continue
        
        event = MESSAGE_BROKER[0] # Pega o evento mais antigo
        
        # Tenta processar com re-tentativas
        success = False
        for attempt in range(MAX_RETRIES):
            if process_event_logic(service_name, event):
                success = True
                break
            else:
                # Falha de entrega simulada, incrementa contador e espera
                setattr(service_name, 'retry_count', attempt + 1)
                logging.warning(f"[{service_name}] Tentativa {attempt+1}/{MAX_RETRIES} falhou. Aguardando...")
                time.sleep(0.2) # Simula backoff
        
        if success:
            MESSAGE_BROKER.popleft() # Remove do broker apenas se processado com sucesso
        else:
            logging.critical(f"[{service_name}] FALHA PERMANENTE após {MAX_RETRIES} tentativas. Evento {event['id']} permanece no broker (DLQ simulado).")
            # Em um cenário real, iria para Dead Letter Queue (DLQ)
            break


def run_experiment():
    # 1. Disparo do evento
    EVENT_ID = "TXN-12345"
    INITIAL_VALUE = 10
    service_a_trigger(EVENT_ID, INITIAL_VALUE)
    
    # 2. Iniciar consumidores em threads
    t_b = threading.Thread(target=subscriber_worker, args=("B",))
    t_c = threading.Thread(target=subscriber_worker, args=("C",))
    t_b.start()
    t_c.start()
    
    # 3. Esperar convergência (timeout de 5s)
    start_wait = time.time()
    while time.time() - start_wait < 5.0:
        # Verifica se todos os serviços processaram o evento
        if len(PROCESSED_EVENTS) == 1 and SERVICE_STATES["B"]["data"] == INITIAL_VALUE and SERVICE_STATES["C"]["data"] == INITIAL_VALUE:
            CONVERGENCE_END_TIME = time.time()
            break
        time.sleep(0.1)
    
    # 4. Finalização e verificação
    t_b.join()
    t_c.join()
    
    convergence_time = CONVERGENCE_END_TIME - CONVERGENCE_START_TIME if CONVERGENCE_END_TIME > 0 else float('inf')

    print("\n=====================================================")
    if convergence_time <= 5.0 and SERVICE_STATES["A"]["data"] == SERVICE_STATES["B"]["data"] == SERVICE_STATES["C"]["data"]:
        print("✅ CRITÉRIO DE SUCESSO ATENDIDO: Convergência em tempo e idempotência garantida.")
        print(f"Tempo total de convergência: {convergence_time:.3f}s")
        print(f"Estado Final Consistente: A={SERVICE_STATES['A']['data']}, B={SERVICE_STATES['B']['data']}, C={SERVICE_STATES['C']['data']}")
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU: Convergência não alcançada ou tempo excedido.")
        print(f"Tempo total de convergência: {convergence_time:.3f}s")
        print(f"Estado Final: A={SERVICE_STATES['A']['data']}, B={SERVICE_STATES['B']['data']}, C={SERVICE_STATES['C']['data']}")
        
    print("=====================================================")

if __name__ == "__main__":
    run_experiment()