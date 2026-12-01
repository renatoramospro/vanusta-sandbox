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

def run_flow(transaction_id, amount, max_retries=3):
    """Fluxo principal com mecanismo de recuperação."""
    print(f"\n--- INICIANDO FLUXO {transaction_id} ---")
    
    # 1. Persistir estado inicial (Pré-condição para recuperação)
    initial_state = {"status": "AGUARDANDO_PAGAMENTO", "amount": amount}
    persist_state(transaction_id, initial_state)
    
    for attempt in range(max_retries):
        try:
            # 2. Executar nó crítico
            process_payment(transaction_id, amount)
            
            # 3. Persistir estado final (Sucesso)
            final_state = {"status": "PAGAMENTO_CONCLUIDO", "amount": amount}
            persist_state(transaction_id, final_state)
            print(f"*** FLUXO {transaction_id} CONCLUÍDO COM SUCESSO ***")
            return True
        
        except ConnectionError as e:
            print(f"[RECUPERAÇÃO] Tentativa {attempt+1} falhou: {e}. Verificando estado persistido...")
            
            # 4. Mecanismo de Recuperação: Ler estado persistido
            current_state = TRANSACTION_LOG.get(transaction_id)
            
            if current_state and current_state.get("status") == "PAGAMENTO_CONCLUIDO":
                print(f"[RECUPERAÇÃO] Estado já finalizado no log. Recuperação bem-sucedida sem reprocessamento.")
                return True # Recuperação imediata
            
            if attempt < max_retries - 1:
                time.sleep(0.1) # Pequena pausa antes de retentar
                continue
            else:
                print(f"!!! FALHA PERMANENTE para {transaction_id} após {max_retries} tentativas. Estado: {current_state}")
                return False

# --- Teste de Recuperação (Simulando falhas) ---
# Rodar várias vezes para verificar a taxa de 100% de recuperação (sem perda/duplicação)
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