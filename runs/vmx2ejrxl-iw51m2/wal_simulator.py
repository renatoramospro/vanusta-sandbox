import os
import json
import hashlib
import time
import random

# --- Configurações ---
LOG_FILE = "transaction.log"
STATE_FILE = "database_state.json"
CHECKPOINT_FILE = "checkpoint.json"

# --- Funções de Utilidade ---
def calculate_crc(data):
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def load_state():
    if not os.path.exists(STATE_FILE):
        return {}
    try:
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("ERRO: Estado corrompido. Iniciando vazio.")
        return {}

def save_state(state):
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def load_checkpoint():
    if not os.path.exists(CHECKPOINT_FILE):
        return 0 # Início do log
    try:
        with open(CHECKPOINT_FILE, 'r') as f:
            return json.load(f).get("last_lsn", 0)
    except json.JSONDecodeError:
        print("ERRO: Checkpoint corrompido. Iniciando do início.")
        return 0

def save_checkpoint(lsn):
    with open(CHECKPOINT_FILE, 'w') as f:
        json.dump({"last_lsn": lsn}, f, indent=2)

# --- Estrutura de Dados ---
# Estado inicial do banco de dados
INITIAL_STATE = {"balance": 100}

# --- Simulação de WAL e Transações ---

def write_log_entry(lsn, tx_id, tx_type, data):
    # Data é um dicionário, serializa para string para CRC
    data_str = json.dumps(data)
    record = {
        "lsn": lsn,
        "tx_id": tx_id,
        "type": tx_type,
        "data": data,
        "crc": calculate_crc(data_str)
    }
    # Simula escrita no disco (append)
    with open(LOG_FILE, 'a') as f:
        f.write(json.dumps(record) + "\n")
    return record

def simulate_transaction(tx_id, initial_state, failure_point):
    # Limpa arquivos para simulação limpa
    for f in [LOG_FILE, STATE_FILE, CHECKPOINT_FILE]:
        if os.path.exists(f):
            os.remove(f)
    
    current_state = initial_state.copy()
    
    print(f"SIMULAÇÃO: TX {tx_id} com falha em {failure_point}")
    
    # 1. BEGIN
    write_log_entry(1, tx_id, "BEGIN", {})
    
    # 2. UPDATE
    old_balance = current_state['balance']
    new_balance = 110
    current_state['balance'] = new_balance
    update_data = {"key": "balance", "old_value": old_balance, "new_value": new_balance}
    write_log_entry(2, tx_id, "UPDATE", update_data)
    
    # 3. COMMIT
    write_log_entry(3, tx_id, "COMMIT", {})
    
    # 4. Simulação de Falha
    if failure_point == "BEFORE_COMMIT_LOG":
        # Falha após UPDATE, antes de COMMIT
        print(">>> FALHA INJETADA: Antes do registro COMMIT.")
        return current_state # Estado não persistido
    
    # Simula fsync após COMMIT (Durabilidade garantida aqui)
    print(">>> LOG FORÇADO AO DISCO (fsync simulado)")
    
    if failure_point == "AFTER_LOG_BEFORE_FSYNC":
        # Falha após COMMIT ser escrito no buffer, mas antes do fsync efetivo
        print(">>> FALHA INJETADA: Após registro COMMIT, mas antes de fsync.")
        # Neste modelo simples, assumimos que se o fsync não ocorreu, o log não é durável.
        # O arquivo de log existe, mas não é garantido que o SO o tenha escrito.
        return current_state 

    # 5. Checkpoint (Simulado após sucesso)
    save_checkpoint(3)
    
    if failure_point == "AFTER_FSYNC_BEFORE_APPLY":
        # Falha após fsync, mas antes de salvar o estado final (Redo necessário)
        print(">>> FALHA INJETADA: Após fsync, mas antes de aplicar estado final.")
        # O estado em STATE_FILE não foi atualizado, mas o log está durável.
        return current_state 

    # Sucesso total
    save_state(current_state)
    return current_state

# --- Recuperação ---

def recover():
    print("\n--- INICIANDO RECUPERAÇÃO ---")
    
    # 1. Carregar estado e checkpoint
    current_state = load_state()
    last_lsn = load_checkpoint()
    
    # Se não há estado, começamos do zero (ou do checkpoint)
    if not current_state:
        current_state = INITIAL_STATE.copy()
        print("Estado inicial carregado.")

    committed_txs = set()
    active_txs = set()
    
    # 2. Scan do Log
    try:
        with open(LOG_FILE, 'r') as f:
            for line in f:
                try:
                    record = json.loads(line)
                    lsn = record['lsn']
                    tx_id = record['tx_id']
                    tx_type = record['type']
                    data = record['data']
                    
                    # Verificação de Integridade (CRC)
                    data_str = json.dumps(data)
                    expected_crc = calculate_crc(data_str)
                    if record['crc'] != expected_crc:
                        print(f"ERRO DE CORRUPÇÃO DETECTADO no LSN {lsn}. Ignorando registro.")
                        continue

                    # Lógica de Transação
                    if tx_type == "BEGIN":
                        active_txs.add(tx_id)
                    elif tx_type == "UPDATE":
                        if tx_id in committed_txs:
                            # Redo: Aplica a mudança se a transação foi confirmada
                            print(f"Redo LSN {lsn}: Aplicando UPDATE para Tx {tx_id}.")
                            current_state[data['key']] = data['new_value']
                        elif tx_id in active_txs:
                            # Undo: Reverte a mudança se a transação está ativa/não confirmada
                            print(f"Undo LSN {lsn}: Revertendo UPDATE para Tx {tx_id}.")
                            current_state[data['key']] = data['old_value']
                    elif tx_type == "COMMIT":
                        committed_txs.add(tx_id)
                        active_txs.discard(tx_id)
                    elif tx_type == "ABORT":
                        active_txs.discard(tx_id)
                except json.JSONDecodeError:
                    print(f"ERRO: Linha corrompida no log.")
                    continue
    except FileNotFoundError:
        print("Log não encontrado. Estado inicial mantido.")

    print(f"Tx Committed: {committed_txs}, Tx Active/Aborted: {active_txs}")
    
    # 3. Persistir estado recuperado
    save_state(current_state)
    print("--- RECUPERAÇÃO CONCLUÍDA. ESTADO SALVO. ---")
    return current_state

# --- Execução Principal ---

if __name__ == "__main__":
    # Limpeza inicial
    for f in [LOG_FILE, STATE_FILE, CHECKPOINT_FILE]:
        if os.path.exists(f):
            os.remove(f)

    initial_state = INITIAL_STATE
    
    # Teste 1: Sucesso total
    simulate_transaction(1, initial_state, "SUCCESS")
    final_state_ok = recover()
    assert final_state_ok['balance'] == 110, "Falha no caso de sucesso."
    print("✅ Teste de Sucesso OK.")

    # Teste 2: Falha antes de registrar COMMIT (Deve reverter para 100)
    simulate_transaction(2, initial_state, "BEFORE_COMMIT_LOG")
    final_state_fail1 = recover()
    assert final_state_fail1['balance'] == 100, "Falha: Transação não confirmada aplicada."
    print("✅ Teste Falha 1 (Antes Log) OK.")

    # Teste 3: Falha após registrar COMMIT, mas antes de fsync (Durabilidade falha -> 100)
    simulate_transaction(3, initial_state, "AFTER_LOG_BEFORE_FSYNC")
    final_state_fail2 = recover()
    assert final_state_fail2['balance'] == 100, "Falha: Commit não durável, transação perdida."
    print("✅ Teste Falha 2 (Antes Fsync) OK.")

    # Teste 4: Falha após fsync, mas antes de aplicar estado (Redo necessário -> 110)
    simulate_transaction(4, initial_state, "AFTER_FSYNC_BEFORE_APPLY")
    final_state_fail3 = recover()
    assert final_state_fail3['balance'] == 110, "Falha: Redo falhou, transação confirmada perdida."
    print("✅ Teste Falha 3 (Após Fsync) OK.")

    print("\n--- TODOS OS TESTES DE RECUPERAÇÃO PASSARAM ---")