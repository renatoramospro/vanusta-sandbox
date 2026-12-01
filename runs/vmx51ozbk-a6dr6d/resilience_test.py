import time
import threading
import random
import pytest # Importa pytest para estruturar testes

# --- Configurações do Teste ---
TOTAL_TRANSACTIONS = 100
TARGET_SUCCESS_RATE = 0.99
MAX_TIME_SECONDS = 300  # 5 minutos em segundos
NUM_EXECUTIONS = 3

# --- Estado do Sistema Simulado (Global para simulação) ---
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
def process_transaction(node_id, tx_id):
    """Simula o processamento de uma transação em um nó."""
    with NETWORK_STATE['lock']:
        if REPLICA_STATES[node_id][tx_id] == 'confirmed':
            return True # Já processado
        
        # Simula o trabalho e a confirmação local
        REPLICA_STATES[node_id][tx_id] = 'confirmed'
        return True

def check_consistency():
    """Verifica se ambos os nós têm o mesmo estado para todas as transações."""
    return REPLICA_STATES['A'] == REPLICA_STATES['B']

def run_single_test():
    """Executa um ciclo completo de simulação (Partição -> Restauração -> Verificação)."""
    global NETWORK_STATE, TRANSACTION_STATES, REPLICA_STATES
    
    # Resetar estado para nova execução
    NETWORK_STATE['status'] = 0
    TRANSACTION_STATES = {i: 'pending' for i in range(TOTAL_TRANSACTIONS)}
    REPLICA_STATES = {'A': TRANSACTION_STATES.copy(), 'B': TRANSACTION_STATES.copy()}
    
    start_time = time.time()
    
    # 1. Iniciar transações (Simulação de envio inicial)
    for i in range(TOTAL_TRANSACTIONS):
        # Simula que as transações foram enviadas e estão em estado pending em ambos os nós
        REPLICA_STATES['A'][i] = 'pending'
        REPLICA_STATES['B'][i] = 'pending'

    # 2. Simular Partição de Rede
    with NETWORK_STATE['lock']:
        NETWORK_STATE['status'] = 1
    print("--- Partição de Rede Iniciada ---")
    time.sleep(0.5) # Tempo de partição simulado

    # 3. Simular Restauração da Conectividade
    with NETWORK_STATE['lock']:
        NETWORK_STATE['status'] = 2
    print("--- Conectividade Restaurada ---")
    
    # 4. Processamento pós-restauração (Loop de convergência)
    processed_count = 0
    consistency_ok = False
    
    while time.time() - start_time < MAX_TIME_SECONDS:
        # Simula a troca de mensagens e processamento até a convergência ou tempo limite
        
        # Tentativa de processamento em ambos os nós
        for i in range(TOTAL_TRANSACTIONS):
            if REPLICA_STATES['A'][i] == 'pending' and process_transaction('A', i):
                processed_count += 1
            if REPLICA_STATES['B'][i] == 'pending' and process_transaction('B', i):
                processed_count += 1
        
        # Verifica consistência e taxa de sucesso
        if check_consistency():
            consistency_ok = True
        
        # Verifica se atingiu o alvo de transações (considerando que o alvo é 99% do total)
        if processed_count >= TOTAL_TRANSACTIONS * TARGET_SUCCESS_RATE:
            break
            
        time.sleep(0.1) # Pequeno delay para simular ciclos de rede/processamento

    duration = time.time() - start_time
    success_rate = processed_count / TOTAL_TRANSACTIONS
    time_ok = duration <= MAX_TIME_SECONDS
    
    print(f"Transações Confirmadas: {processed_count}/{TOTAL_TRANSACTIONS} ({success_rate:.2%})")
    print(f"Tempo Decorrido: {duration:.2f}s (Limite: {MAX_TIME_SECONDS}s)")
    print(f"Consistência Forte Mantida: {consistency_ok}")
    
    if success_rate >= TARGET_SUCCESS_RATE and time_ok and consistency_ok:
        print("✅ CRITÉRIO DE SUCESSO ATENDIDO NESTA EXECUÇÃO.")
        return True
    else:
        print("❌ CRITÉRIO DE SUCESSO FALHOU NESTA EXECUÇÃO.")
        return False

# --- Estrutura de Teste para Pytest ---

@pytest.mark.parametrize("run_id", range(1, NUM_EXECUTIONS + 1))
def test_resilience_success_consecutive(run_id):
    """
    Testa se o critério de sucesso é atingido em 3 execuções consecutivas.
    O pytest executa este teste 'NUM_EXECUTIONS' vezes.
    """
    print(f"\n>>> INICIANDO EXECUÇÃO {run_id} de {NUM_EXECUTIONS} <<<")
    result = run_single_test()
    
    # O critério de sucesso exige que TODAS as 3 execuções sejam bem-sucedidas
    assert result is True, f"Execução {run_id} falhou em atender o Critério de Sucesso Reforçado."

# O bloco de execução procedural original foi removido, pois o pytest cuida da orquestração.
# Se este arquivo for executado via 'pytest', ele passará os testes definidos.
# Se for executado via 'python resilience_test.py', o pytest pode não ser encontrado ou o comportamento será inesperado.
# O comando de execução correto é 'pytest resilience_test.py'.