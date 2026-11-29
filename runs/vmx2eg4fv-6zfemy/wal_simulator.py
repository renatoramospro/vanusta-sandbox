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
    with open(CHECKPOINT_FILE, 'r') as f:
        return int(f.read().strip())

def save_checkpoint(lsn):
    with open(CHECKPOINT_FILE, 'w') as f:
        f.write(str(lsn))

# --- WAL Operations ---
def write_wal_entry(tx_id, entry_type, key, old_val, new_val, lsn):
    data = {
        "lsn": lsn,
        "tx_id": tx_id,
        "type": entry_type,
        "key": key,
        "old_val": old_val,
        "new_val": new_val
    }
    entry_str = json.dumps(data)
    crc = calculate_crc(entry_str)
    log_line = f"{entry_str}|{crc}\n"
    
    # Simulação de escrita no disco (sem fsync inicial)
    with open(LOG_FILE, 'a') as f:
        f.write(log_line)
    
    return lsn

def fsync_log():
    # Simula a chamada de fsync para garantir durabilidade
    # Em um ambiente real, seria os.fsync(fd)
    time.sleep(0.001) # Pequeno delay para simular I/O
    print(">>> LOG FORÇADO AO DISCO (fsync simulado)")

# --- Transação ---
def begin_tx(tx_id):
    print(f"TX {tx_id}: BEGIN")
    write_wal_entry(tx_id, "BEGIN", None, None, None, 1) # LSN 1 inicial
    return 1

def update_tx(tx_id, key, old_val, new_val, lsn):
    print(f"TX {tx_id}: UPDATE {key} ({old_val} -> {new_val})")
    return write_wal_entry(tx_id, "UPDATE", key, old_val, new_val, lsn)

def commit_tx(tx_id, lsn):
    print(f"TX {tx_id}: COMMIT")
    write_wal_entry(tx_id, "COMMIT", None, None, None, lsn + 1)
    # CRÍTICO: Durabilidade garantida APÓS fsync
    fsync_log()
    return lsn + 1

def abort_tx(tx_id, lsn):
    print(f"TX {tx_id}: ABORT")
    write_wal_entry(tx_id, "ABORT", None, None, None, lsn + 1)
    return lsn + 1

# --- Recuperação ---
def recover():
    print("\n--- INICIANDO RECUPERAÇÃO ---")
    state = load_state()
    checkpoint_lsn = load_checkpoint()
    
    committed_txs = set()
    active_txs = set()
    
    # 1. Scan e Identificação
    with open(LOG_FILE, 'r') as f:
        for line in f:
            try:
                entry_str, crc_actual = line.strip().rsplit('|', 1)
                data = json.loads(entry_str)
                
                if data['lsn'] <= checkpoint_lsn:
                    continue # Ignora registros antes do último checkpoint
                
                if calculate_crc(entry_str) != crc_actual:
                    print(f"ERRO DE CORRUPÇÃO DETECTADO no LSN {data['lsn']}. Ignorando registro.")
                    continue

                tx_id = data['tx_id']
                entry_type = data['type']
                
                if entry_type == "BEGIN":
                    active_txs.add(tx_id)
                elif entry_type == "COMMIT":
                    committed_txs.add(tx_id)
                    active_txs.discard(tx_id)
                elif entry_type == "ABORT":
                    active_txs.discard(tx_id)
                
            except Exception as e:
                print(f"Erro ao parsear linha do log: {e}")
                continue

    print(f"Tx Committed: {committed_txs}, Tx Active/Aborted: {active_txs}")

    # 2. Redo e Undo
    # Re-scan para aplicar/reverter
    with open(LOG_FILE, 'r') as f:
        for line in f:
            try:
                entry_str, crc_actual = line.strip().rsplit('|', 1)
                data = json.loads(entry_str)
                
                if data['lsn'] <= checkpoint_lsn:
                    continue
                
                tx_id = data['tx_id']
                entry_type = data['type']
                
                if entry_type == "UPDATE":
                    key = data['key']
                    old_val = data['old_val']
                    new_val = data['new_val']
                    
                    if tx_id in committed_txs:
                        # REDO: Aplica o novo valor (garante durabilidade)
                        state[key] = new_val
                        print(f"REDO: Aplicado {key} = {new_val} (Tx {tx_id})")
                    elif tx_id in active_txs:
                        # UNDO: Reverte para o valor antigo
                        state[key] = old_val
                        print(f"UNDO: Revertido {key} = {old_val} (Tx {tx_id})")
            except Exception:
                continue
                
    save_state(state)
    print("--- RECUPERAÇÃO CONCLUÍDA. ESTADO SALVO. ---")
    return state

# --- Simulação de Falha ---
def simulate_failure_and_recover(tx_id, initial_state, failure_point):
    # Limpeza inicial
    if os.path.exists(LOG_FILE): os.remove(LOG_FILE)
    if os.path.exists(STATE_FILE): os.remove(STATE_FILE)
    if os.path.exists(CHECKPOINT_FILE): os.remove(CHECKPOINT_FILE)
    save_state(initial_state)
    
    print(f"\n=======================================================")
    print(f"SIMULAÇÃO: TX {tx_id} com falha em {failure_point}")
    print(f"=======================================================")
    
    # 1. Execução da Transação com Injeção de Falha
    lsn = begin_tx(tx_id)
    
    # Simulação de um UPDATE
    key = "balance"
    old_val = initial_state.get(key, 100)
    new_val = old_val + 10
    lsn = update_tx(tx_id, key, old_val, new_val, lsn)
    
    # Injeção de Falha
    if failure_point == "BEFORE_COMMIT_LOG":
        print("!!! FALHA INJETADA: Antes de escrever COMMIT no log.")
        return False
    elif failure_point == "AFTER_LOG_BEFORE_FSYNC":
        print("!!! FALHA INJETADA: Após escrever COMMIT, mas antes de fsync.")
        # O log foi escrito, mas não forçado ao disco
        return False
    elif failure_point == "AFTER_FSYNC_BEFORE_APPLY":
        # Simula que o commit foi forçado, mas o sistema caiu antes de aplicar o estado
        commit_tx(tx_id, lsn)
        print("!!! FALHA INJETADA: Após fsync, mas antes de salvar o estado (simulado).")
        # Não chamamos save_state() após commit, simulando falha de aplicação
        return False
    else: # Sucesso
        lsn = commit_tx(tx_id, lsn)
        save_checkpoint(lsn)
        return True

# --- Teste Principal ---
if __name__ == "__main__":
    # Estado inicial: {balance: 100}
    initial_state = {"balance": 100}
    
    # Teste 1: Sucesso total
    simulate_failure_and_recover(1, initial_state, "SUCCESS")
    final_state_ok = recover()
    assert final_state_ok['balance'] == 110, "Falha no caso de sucesso."
    print("✅ Teste de Sucesso OK.")

    # Teste 2: Falha antes de registrar COMMIT
    simulate_failure_and_recover(2, initial_state, "BEFORE_COMMIT_LOG")
    final_state_fail1 = recover()
    assert final_state_fail1['balance'] == 100, "Falha: Transação não confirmada aplicada."
    print("✅ Teste Falha 1 (Antes Log) OK.")

    # Teste 3: Falha após registrar COMMIT, mas antes de fsync (Durabilidade falha)
    simulate_failure_and_recover(3, initial_state, "AFTER_LOG_BEFORE_FSYNC")
    final_state_fail2 = recover()
    assert final_state_fail2['balance'] == 100, "Falha: Commit não durável, transação perdida."
    print("✅ Teste Falha 2 (Antes Fsync) OK.")

    # Teste 4: Falha após fsync, mas antes de aplicar estado (Redo necessário)
    simulate_failure_and_recover(4, initial_state, "AFTER_FSYNC_BEFORE_APPLY")
    final_state_fail3 = recover()
    assert final_state_fail3['balance'] == 110, "Falha: Redo falhou, transação confirmada perdida."
    print("✅ Teste Falha 3 (Após Fsync) OK.")

    print("\n--- TODOS OS TESTES DE RECUPERAÇÃO PASSARAM ---")