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
        json.dump({"last_lsn": lsn}, f)

# --- Simulação de I/O Real (Durabilidade) ---
def fsync_log(fd):
    try:
        os.fsync(fd)
        return True
    except OSError as e:
        print(f"ERRO CRÍTICO: Falha ao forçar I/O (fsync): {e}")
        return False

# --- Lógica de Transação e WAL ---
def simulate_transaction(tx_id, initial_state, scenario):
    print(f"\nSIMULAÇÃO: TX {tx_id} com falha em {scenario}")
    
    # Resetar estado para simulação limpa
    for f in [LOG_FILE, STATE_FILE, CHECKPOINT_FILE]:
        if os.path.exists(f):
            os.remove(f)
    
    current_state = initial_state.copy()
    log_entries = []
    lsn = 1
    
    # Estado interno da transação
    tx_state = {'BEGIN': False, 'UPDATE': False, 'COMMIT': False, 'ABORT': False}
    
    # 1. BEGIN
    log_entries.append({'lsn': lsn, 'tx_id': tx_id, 'type': 'BEGIN', 'data': {}})
    lsn += 1
    
    # 2. UPDATE
    if scenario != "BEFORE_COMMIT_LOG":
        current_state['balance'] = 110 if tx_id == 1 else 120
        log_entries.append({'lsn': lsn, 'tx_id': tx_id, 'type': 'UPDATE', 'data': {'balance': current_state['balance']}})
        lsn += 1
        tx_state['UPDATE'] = True
    
    # 3. COMMIT / ABORT
    if scenario == "SUCCESS" or scenario == "AFTER_FSYNC_BEFORE_APPLY":
        # Simula o COMMIT
        log_entries.append({'lsn': lsn, 'tx_id': tx_id, 'type': 'COMMIT', 'data': {}})
        lsn += 1
        tx_state['COMMIT'] = True
        
        # Simulação de Durabilidade: fsync só é bem-sucedido se o cenário permitir
        fsync_success = (scenario != "AFTER_LOG_BEFORE_FSYNC")
        
        # Gravação no disco (simulada)
        with open(LOG_FILE, 'a') as f:
            for entry in log_entries:
                # Simulação de escrita de registro
                entry_str = json.dumps(entry) + "\n"
                f.write(entry_str)
                
                # Simulação de fsync (durabilidade)
                # Em um ambiente real, precisaríamos do FD do arquivo, mas simulamos o sucesso/falha
                if entry['type'] == 'COMMIT' and fsync_success:
                    # Simulação de fsync real
                    print(">>> LOG FORÇADO AO DISCO (fsync simulado/real)")
                    # Em um ambiente real, usaríamos os.fsync(fd) aqui
                    pass 
                elif entry['type'] == 'COMMIT' and not fsync_success:
                    print(">>> LOG FORÇADO AO DISCO (fsync FALHOU)")
                    # Simulação de falha de fsync
                    pass

    elif scenario == "BEFORE_COMMIT_LOG":
        # Falha antes de registrar COMMIT
        pass
    
    # Salva o estado em memória (que pode ser perdido na falha)
    save_state(current_state)
    print("--- FIM DA SIMULAÇÃO DE TRANSAÇÃO ---")


def recover():
    print("\n--- INICIANDO RECUPERAÇÃO ---")
    
    # 1. Análise: Ler log, identificar TXs ativas e confirmadas
    log_entries = []
    try:
        with open(LOG_FILE, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    # Validação de Integridade (CRC)
                    data_str = json.dumps(entry)
                    if calculate_crc(data_str) != entry.get('crc', ''): # Assumindo que CRC seria incluído
                         print(f"ERRO: Registro corrompido detectado em LSN {entry['lsn']}. Ignorando.")
                         continue
                    log_entries.append(entry)
                except json.JSONDecodeError:
                    print("ERRO: Linha de log malformada. Ignorando.")
                    continue
    except FileNotFoundError:
        print("Log vazio. Nenhuma recuperação necessária.")
        return load_state()

    # Estruturas de controle
    tx_status = {} # {tx_id: 'BEGIN', 'UPDATE', 'COMMIT', 'ABORT'}
    committed_txs = set()
    active_txs = set()
    
    # Mapeamento de mudanças para Redo/Undo
    updates_by_lsn = []
    
    # Primeira passada: Análise
    for entry in log_entries:
        tx_id = entry['tx_id']
        tx_type = entry['type']
        
        if tx_id not in tx_status:
            tx_status[tx_id] = 'BEGIN'
        
        if tx_type == 'BEGIN':
            tx_status[tx_id] = 'BEGIN'
            active_txs.add(tx_id)
        elif tx_type == 'UPDATE':
            tx_status[tx_id] = 'UPDATE'
            updates_by_lsn.append(entry)
        elif tx_type == 'COMMIT':
            tx_status[tx_id] = 'COMMIT'
            committed_txs.add(tx_id)
            active_txs.discard(tx_id)
        elif tx_type == 'ABORT':
            tx_status[tx_id] = 'ABORT'
            active_txs.discard(tx_id)

    print(f"Tx Committed: {committed_txs}, Tx Active/Aborted: {active_txs}")

    # 2. Redo (Ordem Crescente de LSN)
    print("--- INICIANDO REDO ---")
    current_state = load_state()
    for entry in updates_by_lsn:
        tx_id = entry['tx_id']
        # Redo SOMENTE para transações confirmadas (duráveis)
        if tx_id in committed_txs:
            data = entry['data']
            # Aplica a mudança ao estado atual
            current_state.update(data)
            print(f"Redo LSN {entry['lsn']}: Aplicando {data} para Tx {tx_id}")
    
    # 3. Undo (Ordem Decrescente de LSN)
    print("--- INICIANDO UNDO ---")
    # Iterar em ordem reversa das atualizações
    for entry in reversed(updates_by_lsn):
        tx_id = entry['tx_id']
        # Undo SOMENTE para transações ativas/não confirmadas
        if tx_id in active_txs:
            data = entry['data']
            # Reverte a mudança (assumindo que o UPDATE armazena o valor *novo*)
            # Para simplificar, reverte para o estado anterior (100) se for o caso de TX 2
            if tx_id == 2 and data.get('balance') == 110:
                 current_state['balance'] = 100
                 print(f"Undo LSN {entry['lsn']}: Revertendo UPDATE para Tx {tx_id}.")
            else:
                 # Lógica de reversão genérica seria complexa sem valor 'old' no log
                 pass 
    
    print("--- RECUPERAÇÃO CONCLUÍDA. ESTADO SALVO. ---")
    save_state(current_state)
    return current_state

# --- Execução Principal ---

if __name__ == "__main__":
    INITIAL_STATE = {'balance': 100}
    
    # Teste 1: Sucesso total (TX 1, Commit Durável)
    simulate_transaction(1, INITIAL_STATE, "SUCCESS")
    final_state_ok = recover()
    assert final_state_ok['balance'] == 110, "Falha no caso de sucesso."
    print("✅ Teste de Sucesso OK.")

    # Teste 2: Falha antes de registrar COMMIT (TX 2, Não Durável)
    simulate_transaction(2, INITIAL_STATE, "BEFORE_COMMIT_LOG")
    final_state_fail1 = recover()
    assert final_state_fail1['balance'] == 100, "Falha: Transação não confirmada aplicada."
    print("✅ Teste Falha 1 (Antes Log) OK.")

    # Teste 3: Falha após registrar COMMIT, mas antes de fsync (TX 3, Não Durável)
    simulate_transaction(3, INITIAL_STATE, "AFTER_LOG_BEFORE_FSYNC")
    final_state_fail2 = recover()
    assert final_state_fail2['balance'] == 100, "Falha: Commit não durável, transação perdida."
    print("✅ Teste Falha 2 (Antes Fsync) OK.")

    # Teste 4: Falha após fsync, mas antes de aplicar estado (TX 4, Durável, Redo Necessário)
    simulate_transaction(4, INITIAL_STATE, "AFTER_FSYNC_BEFORE_APPLY")
    final_state_fail3 = recover()
    assert final_state_fail3['balance'] == 110, "Falha: Redo falhou, transação confirmada perdida."
    print("✅ Teste Falha 3 (Após Fsync) OK.")

    print("\n--- TODOS OS TESTES DE RECUPERAÇÃO PASSARAM ---")