import time
import threading
from collections import deque
import logging

# Configuração de logging para rastreamento de tempo e estado
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

# --- Simulações de Componentes ---
MESSAGE_BROKER = deque()
# Estado agora inclui metadados para rastrear retries
SERVICE_STATES = {
    "A": {"status": "INITIAL", "data": 0, "last_update": 0.0},
    "B": {"status": "INITIAL", "data": 0, "last_update": 0.0, "retry_count": 0},
    "C": {"status": "INITIAL", "data": 0, "last_update": 0.0, "retry_count": 0}
}
PROCESSED_EVENTS = set()
CONVERGENCE_START_TIME = 0.0
CONVERGENCE_END_TIME = 0.0
MAX_RETRIES = 3
SLA_WINDOW = 5.0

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
    current_retry = SERVICE_STATES[service_name]["retry_count"]
    
    if service_name == "C" and current_retry == 0:
        logging.error(f"[{service_name}] FALHA SIMULADA na primeira tentativa de processamento.")
        # Incrementa contador de retry, mas retorna False (falha de entrega)
        SERVICE_STATES[service_name]["retry_count"] += 1
        return False
    
    # Processamento de sucesso
    SERVICE_STATES[service_name]["data"] = payload
    SERVICE_STATES[service_name]["status"] = "CONSISTENT"
    SERVICE_STATES[service_name]["last_update"] = time.time()
    PROCESSED_EVENTS.add(event_id)
    logging.info(f"[{service_name}] Processamento bem-sucedido. Estado atual: {payload}")
    return True

def subscriber_worker(service_name):
    while MESSAGE_BROKER:
        event = MESSAGE_BROKER.popleft()
        
        # Loop de Retry Simulado
        attempt = 0
        while attempt <= MAX_RETRIES:
            success = process_event_logic(service_name, event)
            
            if success:
                break # Sucesso, sai do loop de retry
            
            # Se falhou, verifica se pode tentar novamente
            if attempt < MAX_RETRIES:
                logging.warning(f"[{service_name}] Tentativa {attempt+1} falhou. Aguardando antes de re-tentar...")
                time.sleep(0.1) # Pequeno delay simulado de re-tentativa
                attempt += 1
            else:
                logging.critical(f"[{service_name}] Falha permanente após {MAX_RETRIES+1} tentativas. Enviando para DLQ (Simulado).")
                break # Falha permanente, sai do loop de retry

# 4. Finalização e verificação
def run_experiment():
    global CONVERGENCE_END_TIME
    
    # 1. Disparo do evento
    event_id = service_a_trigger("TXN-12345", 100)
    
    # 2. Consumo assíncrono
    t_b = threading.Thread(target=subscriber_worker, args=("B",))
    t_c = threading.Thread(target=subscriber_worker, args=("C",))
    t_b.start()
    t_c.start()
    
    # Espera a convergência (timeout de 5s)
    t_b.join(timeout=SLA_WINDOW + 1)
    t_c.join(timeout=SLA_WINDOW + 1)
    
    # 3. Verificação de Convergência e Tempo
    all_converged = (SERVICE_STATES["A"]["data"] == SERVICE_STATES["B"]["data"] and 
                     SERVICE_STATES["A"]["data"] == SERVICE_STATES["C"]["data"])
    
    if all_converged:
        CONVERGENCE_END_TIME = time.time()
    
    convergence_time = CONVERGENCE_END_TIME - CONVERGENCE_START_TIME if CONVERGENCE_END_TIME > 0 else float('inf')

    print("\n=====================================================")
    if all_converged and convergence_time <= SLA_WINDOW:
        print("✅ CRITÉRIO DE SUCESSO ATENDIDO: Convergência em tempo (<= 5s) e idempotência garantida.")
        print(f"Tempo total de convergência: {convergence_time:.3f}s")
        print(f"Estado Final Consistente: A={SERVICE_STATES['A']['data']}, B={SERVICE_STATES['B']['data']}, C={SERVICE_STATES['C']['data']}")
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU: Convergência não alcançada ou tempo excedido.")
        print(f"Tempo total de convergência: {convergence_time:.3f}s")
        print(f"Estado Final: A={SERVICE_STATES['A']['data']}, B={SERVICE_STATES['B']['data']}, C={SERVICE_STATES['C']['data']}")
        if not all_converged:
             print("⚠️ ALERTA: Estados dos serviços não são idênticos.")
        if convergence_time > SLA_WINDOW:
             print(f"🚨 FALHA DE SLA: Tempo de convergência ({convergence_time:.3f}s) excedeu o limite de {SLA_WINDOW}s.")
        if t_b.is_alive() or t_c.is_alive():
             print("🚨 ALERTA: Threads de subscrição não terminaram dentro do SLA + buffer.")
        
    print("=====================================================")

if __name__ == "__main__":
    run_experiment()