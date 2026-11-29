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
        # Falha após COMMIT ser escrito no buff, mas antes de fsync
        print(">>> FALHA INJETADA: Após COMMIT, antes de fsync.")
        return current_state # Estado não persistido
    
    if failure_point == "AFTER_FSYNC_BEFORE_APPLY":
        # Falha após fsync, mas antes de aplicar estado no disco
        print(">>> FALHA INJETADA: Após fsync, antes de aplicar estado.")
        return current_state # Estado não persistido

    # Sucesso total
    save_state(current_state)
    return current_state

def recover():
    print("\n--- INICIANDO RECUPERAÇÃO ---")
    
    if not os.path.exists(LOG_FILE):
        print("Log não encontrado. Estado inicial carregado.")
        return INITIAL_STATE.copy()

    with open(LOG_FILE, 'r') as f:
        log_lines = f.readlines()

    # 1. Análise do Log
    log_records = []
    for line in log_lines:
        try:
            record = json.loads(line.strip())
            # Validação de integridade (CRC)
            data_str = json.dumps(record['data'])
            if record['crc'] != calculate_crc(data_str):
                print(f"ERRO DE INTEGRIDADE: CRC falhou no LSN {record['lsn']}. Ignorando registro.")
                continue
            log_records.append(record)
        except json.JSONDecodeError:
            print("ERRO: Linha de log corrompida (JSON inválido). Ignorando.")
            continue

    # Ordenar por LSN (garantido pela escrita, mas bom para robustez)
    log_records.sort(key=lambda x: x['lsn'])
    
    committed_txs = set()
    active_txs = set()
    
    # Mapeamento de mudanças para Redo/Undo
    updates_to_redo = {} # {tx_id: list_of_updates}
    updates_to_undo = {} # {tx_id: list_of_updates}

    for record in log_records:
        tx_id = record['tx_id']
        tx_type = record['type']
        
        if tx_type == "BEGIN":
            active_txs.add(tx_id)
        elif tx_type == "COMMIT":
            committed_txs.add(tx_id)
            active_txs.discard(tx_id)
        elif tx_type == "ABORT":
            active_txs.discard(tx_id)
        elif tx_type == "UPDATE":
            # Armazenar a mudança para Redo (new_value) e Undo (old_value)
            if tx_id in updates_to_redo:
                updates_to_redo[tx_id].append(record)
            else:
                updates_to_redo[tx_id] = [record]
            
            if tx_id in updates_to_undo:
                updates_to_undo[tx_id].append(record)
            else:
                updates_to_undo[tx_id] = [record]

    print(f"Tx Committed: {committed_txs}, Tx Active/Aborted: {active_txs}")

    # 2. Aplicação do Estado Base (Carregar do disco se existir)
    current_state = load_state()
    if not current_state:
        current_state = INITIAL_STATE.copy()
    
    # 3. Fase de REDO (Ordem Crescente de LSN)
    print("--- INICIANDO REDO ---")
    for record in log_records:
        if record['type'] == "UPDATE" and record['tx_id'] in committed_txs:
            update = record['data']
            key = update['key']
            new_value = update['new_value']
            
            # Aplica a mudança, garantindo que o commit foi durável
            current_state[key] = new_value
            print(f"Redo LSN {record['lsn']}: Aplicando {key} = {new_value} para Tx {record['tx_id']}")

    # 4. Fase de UNDO (Ordem Decrescente de LSN)
    print("--- INICIANDO UNDO ---")
    # Iterar sobre os registros do log em ordem reversa
    for record in reversed(log_records):
        if record['type'] == "UPDATE" and record['tx_id'] in active_txs:
            update = record['data']
            key = update['key']
            old_value = update['old_value']
            
            # Reverte a mudança para o valor anterior
            current_state[key] = old_value
            print(f"Undo LSN {record['lsn']}: Revertendo {key} = {old_value} para Tx {record['tx_id']}")

    print("--- RECUPERAÇÃO CONCLUÍDA. ESTADO SALVO. ---")
    save_state(current_state)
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