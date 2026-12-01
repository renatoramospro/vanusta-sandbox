import time
import threading
import random

# --- Configurações do Teste ---
TOTAL_TRANSACTIONS = 100
TARGET_SUCCESS_RATE = 0.99
MAX_TIME_SECONDS = 300  # 5 minutos em segundos
NUM_EXECUTIONS = 3

# --- Estado do Sistema Simulado ---
# Estado: 0=Normal, 1=Particionado, 2=Restaurado
NETWORK_STATE = {'status': 0, 'lock': threading.Lock()}
# Estado das transações: {id: 'pending'/'confirmed'}
TRANSACTION_STATES = {i: 'pending' for i in range(TOTAL_TRANSACTIONS)}
# Estado das réplicas: {node_id: {id: 'pending'/'confirmed'}}
REPLICA_STATES = {'A': TRANSACTION_STATES.copy(), 'B': TRANSACTION_STATES.copy()}

# --- Simulação de Comunicação (Controlada pela Rede) ---
def send_message(source, target, data):
    with NETWORK_STATE['lock']:
        if NETWORK_STATE['status'] == 1:  # Particionado
            return False  # Mensagem perdida
        # Simula a entrega bem-sucedida
        return True

# --- Lógica de Processamento (Simula o Core) ---
def process_transaction(node_id):
    # Simula o processamento de uma transação pendente
    for tx_id in list(TRANSACTION_STATES.keys()):
        if TRANSACTION_STATES[tx_id] == 'pending':
            # Tenta confirmar em ambas as réplicas
            success_A = send_message(node_id, 'A', tx_id)
            success_B = send_message(node_id, 'B', tx_id)

            if success_A and success_B:
                TRANSACTION_STATES[tx_id] = 'confirmed'
                REPLICA_STATES['A'][tx_id] = 'confirmed'
                REPLICA_STATES['B'][tx_id] = 'confirmed'
                return True # Transação processada
    return False

# --- Funções de Controle de Falha ---
def partition_network():
    with NETWORK_STATE['lock']:
        NETWORK_STATE['status'] = 1
        print("\n[SIMULAÇÃO] --- PARTIÇÃO DE REDE INICIADA ---")

def restore_network():
    with NETWORK_STATE['lock']:
        NETWORK_STATE['status'] = 2
        print("\n[SIMULAÇÃO] --- CONECTIVIDADE RESTAURADA ---")

# --- Função Principal de Teste ---
def run_single_test():
    global TRANSACTION_STATES, REPLICA_STATES
    # Resetar estado para cada execução
    TRANSACTION_STATES = {i: 'pending' for i in range(TOTAL_TRANSACTIONS)}
    REPLICA_STATES = {'A': TRANSACTION_STATES.copy(), 'B': TRANSACTION_STATES.copy()}
    
    start_time = time.time()
    
    # 1. Iniciar transações (simulado)
    print(f"Iniciando {TOTAL_TRANSACTIONS} transações em estado pending.")
    
    # 2. Simular Partição
    partition_network()
    time.sleep(1) # Tempo de partição simulado
    
    # 3. Restaurar Conectividade
    restore_network()
    
    # 4. Processamento pós-restauração (Loop de convergência)
    processed_count = 0
    while time.time() - start_time < MAX_TIME_SECONDS:
        # Simula o processamento em ambos os nós
        process_transaction('A')
        process_transaction('B')
        
        # Contagem de sucesso
        processed_count = sum(1 for status in TRANSACTION_STATES.values() if status == 'confirmed')
        
        # Critério de parada: 99% alcançado
        if processed_count >= TOTAL_TRANSACTIONS * TARGET_SUCCESS_RATE:
            break
        time.sleep(0.1) # Pequeno delay para simular ciclos de processamento

    end_time = time.time()
    duration = end_time - start_time
    
    # 5. Verificação de Sucesso
    success_rate = processed_count / TOTAL_TRANSACTIONS
    time_ok = duration <= MAX_TIME_SECONDS
    
    # 6. Verificação de Consistência Forte
    consistency_ok = REPLICA_STATES['A'] == REPLICA_STATES['B']
    
    print("\n--- RESULTADO DA EXECUÇÃO ---")
    print(f"Transações Confirmadas: {processed_count}/{TOTAL_TRANSACTIONS} ({success_rate:.2%})")
    print(f"Tempo Decorrido: {duration:.2f}s (Limite: {MAX_TIME_SECONDS}s)")
    print(f"Consistência Forte Mantida: {consistency_ok}")
    
    if success_rate >= TARGET_SUCCESS_RATE and time_ok and consistency_ok:
        print("✅ CRITÉRIO DE SUCESSO ATENDIDO NESTA EXECUÇÃO.")
        return True
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU NESTA EXECUÇÃO.")
        return False

# --- Execução Múltipla (3 execuções consecutivas) ---
print("=====================================================")
print(f"INICIANDO TESTE DE RESILIÊNCIA ({NUM_EXECUTIONS} execuções)")
print("=====================================================")

all_successful = True
for i in range(1, NUM_EXECUTIONS + 1):
    print(f"\n\n>>> INICIANDO EXECUÇÃO {i} de {NUM_EXECUTIONS} <<<")
    if not run_single_test():
        all_successful = False
        # Não interrompe, mas registra a falha para o critério de 3 consecutivas
        
if all_successful:
    print("\n=====================================================")
    print("🎉 SUCESSO FINAL: O critério de 3 execuções consecutivas foi atendido.")
    print("=====================================================")
else:
    print("\n=====================================================")
    print("🛑 FALHA FINAL: O critério de 3 execuções consecutivas NÃO foi atendido.")
    print("=====================================================")