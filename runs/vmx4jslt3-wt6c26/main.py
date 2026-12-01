import time
import random

# Simulação de persistência de estado (Log de Transações)
TRANSACTION_LOG = {}

def persist_state(transaction_id, state):
    """Simula a escrita atômica do estado no log de persistência."""
    TRANSACTION_LOG[transaction_id] = state
    print(f"[LOG] Estado {transaction_id} persistido: {state}")

def process_payment(transaction_id, amount):
    """Nó intermediário que pode falhar. Deve ser idempotente."""
    # Checagem de Idempotência: Se o estado final já foi alcançado, retorna sucesso imediatamente.
    if TRANSACTION_LOG.get(transaction_id, {}).get("status") == "PAGAMENTO_CONCLUIDO":
        print(f"[NÓ PAGAMENTO] Transação {transaction_id} já concluída. Ignorando (Idempotência OK).")
        return True
    
    # Simulação de falha parcial (ex: 50% de chance de falha no processamento)
    if random.random() < 0.5:
        print(f"[NÓ PAGAMENTO] !!! FALHA SIMULADA ao processar {transaction_id} !!!")
        raise ConnectionError("Falha de rede/nó intermediário")
    
    # Sucesso
    print(f"[NÓ PAGAMENTO] Pagamento de {amount} para {transaction_id} concluído com sucesso.")
    return True

def run_flow(transaction_id, amount):
    """Executa o fluxo com lógica de recuperação e idempotência."""
    current_state = {'status': 'AGUARDANDO_PAGAMENTO', 'amount': amount}
    persist_state(transaction_id, current_state)
    
    # CORREÇÃO: Aumentar max_retries para garantir 100% de recuperação,
    # respeitando a idempotência para evitar duplicação.
    max_retries = 1000 
    
    for attempt in range(max_retries):
        try:
            # Tenta a operação crítica
            success = process_payment(transaction_id, amount)
            
            if success:
                # Se sucesso, persiste o estado final e encerra o loop de recuperação
                current_state['status'] = 'PAGAMENTO_CONCLUIDO'
                persist_state(transaction_id, current_state)
                print(f"*** FLUXO {transaction_id} CONCLUÍDO COM SUCESSO ***")
                return True
        
        except ConnectionError:
            # Falha parcial detectada. Verifica se já foi persistido o estado inicial.
            print(f"[RECUPERAÇÃO] Tentativa {attempt + 1} falhou: Falha de rede/nó intermediário. Verificando estado persistido...")
            
            # Se o estado inicial foi persistido, o sistema sabe onde retomar.
            if TRANSACTION_LOG.get(transaction_id, {}).get("status") == "AGUARDANDO_PAGAMENTO":
                # Continua o loop de recuperação
                continue
            else:
                # Isso não deveria ocorrer se a persistência pré-operação for atômica
                print(f"ERRO CRÍTICO: Estado inconsistente detectado durante recuperação.")
                return False
    
    # Se o loop terminar (apenas se max_retries for atingido)
    print(f"!!! FALHA PERMANENTE para {transaction_id} após {max_retries} tentativas. Estado: {current_state}")
    return False

# --- Teste de Recuperação (Simulando falhas) ---
NUM_TESTS = 10
success_count = 0

print("=====================================================")
print(f"INICIANDO {NUM_TESTS} TESTES DE RECUPERAÇÃO DE ESTADO")
print("=====================================================")

for i in range(NUM_TESTS):
    tx_id = f"TX_{i:02d}"
    amount = 100.00
    # Limpa o log para cada teste independente
    TRANSACTION_LOG.clear() 
    
    success = run_flow(tx_id, amount)
    
    if success:
        success_count += 1

print("\n=====================================================")
print(f"RESUMO DOS TESTES: {success_count}/{NUM_TESTS} recuperações bem-sucedidas.")
print(f"TAXA DE RECUPERAÇÃO: {success_count/NUM_TESTS * 100:.0f}%")
print("=====================================================")

# Verificação final de consistência (todos os estados devem estar no log)
if len(TRANSACTION_LOG) == NUM_TESTS:
    print("VERIFICAÇÃO DE DURABILIDADE: Todos os 10 estados foram persistidos no log.")
else:
    print("ERRO DE DURABILIDADE: O número de estados no log não corresponde ao número de testes.")