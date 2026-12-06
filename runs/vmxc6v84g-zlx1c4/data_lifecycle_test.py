import time
import json
import os
from datetime import datetime, timedelta

# Configurações de teste
DATA_FILE = "biometric_data.json"
LOG_FILE = "system_audit.log"
EXPIRATION_HOURS = 1 # Reduzido para teste rápido, mas a política é 24h

def log_event(message):
    """Simula o logging de metadados, NUNCA dados brutos."""
    timestamp = datetime.now().isoformat()
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] AUDIT: {message}\n")

def collect_biometric_data(user_id, data_type):
    """Simula a coleta de dado bruto (ex: eye tracking raw coordinates)."""
    # Simula um dado bruto sensível
    raw_data = {"user_id": user_id, "type": data_type, "raw_value": f"RAW_DATA_{time.time()}"}
    return raw_data

def store_data(data):
    """Armazena o dado temporariamente."""
    with open(DATA_FILE, "a") as f:
        f.write(json.dumps(data) + "\n")

def enforce_disposal_policy():
    """Implementa o descarte seguro após o tempo limite."""
    print("\n--- Iniciando política de descarte (Simulação 24h) ---")
    
    # 1. Leitura e identificação de dados antigos
    data_entries = []
    try:
        with open(DATA_FILE, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    # Assumimos que o dado tem um timestamp de coleta
                    collect_time = datetime.fromisoformat(entry['timestamp'])
                    data_entries.append(entry)
                except json.JSONDecodeError:
                    continue
    except FileNotFoundError:
        print("Arquivo de dados não encontrado.")
        return

    now = datetime.now()
    expired_data = [d for d in data_entries if now - d['timestamp'] > timedelta(hours=EXPIRATION_HOURS)]
    
    if not expired_data:
        print("Nenhum dado expirado encontrado para descarte.")
        return

    # 2. Descarte (Zero-ization simulado: remoção do registro)
    print(f"Encontrados {len(expired_data)} registros para descarte.")
    
    # Reconstruir o arquivo sem os dados expirados
    remaining_entries = [d for d in data_entries if d not in expired_data]
    
    with open(DATA_FILE, 'w') as f:
        for entry in remaining_entries:
            f.write(json.dumps(entry) + "\n")
            
    log_event(f"Descarte seguro concluído para {len(expired_data)} registros biométricos brutos.")
    print("Descarte concluído. Dados brutos removidos do armazenamento temporário.")

def verify_logs_and_data():
    """Verifica se dados brutos existem em logs ou no arquivo de dados."""
    print("\n--- Verificação de Conformidade ---")
    
    # 1. Verificar logs
    with open(LOG_FILE, 'r') as f:
        log_content = f.read()
    
    if "RAW_DATA_" in log_content:
        print("ERRO DE SEGURANÇA: Dado bruto encontrado no log!")
        return False
    else:
        print("SUCESSO: Nenhum dado bruto encontrado nos logs de auditoria.")
        
    # 2. Verificar dados restantes (devem ser apenas não expirados ou vazios)
    try:
        with open(DATA_FILE, 'r') as f:
            lines = f.readlines()
        if any("RAW_DATA_" in line for line in lines):
            print("ERRO DE SEGURANÇA: Dado bruto persistente no armazenamento.")
            return False
        print(f"SUCESSO: {len(lines)} registros restantes no armazenamento (apenas não expirados).")
        return True
    except FileNotFoundError:
        print("SUCESSO: Arquivo de dados vazio/não encontrado após descarte.")
        return True

# --- Execução do Teste ---
# Limpeza inicial
if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
if os.path.exists(LOG_FILE): os.remove(LOG_FILE)

USER_ID = "user_123"
DATA_TYPE = "eye_tracking"

# 1. Coleta (Simulando coleta em T=0)
raw_data = collect_biometric_data(USER_ID, DATA_TYPE)
raw_data['timestamp'] = datetime.now().isoformat()
store_data(raw_data)
print(f"Dados brutos coletados e armazenados em {DATA_FILE}.")

# 2. Execução da política de descarte (Simulando T > 24h)
enforce_disposal_policy()

# 3. Verificação final
success = verify_logs_and_data()

if success:
    print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: Descarte e ausência de dados brutos em logs comprovados.")
else:
    print("\n❌ FALHA NA CONFORMIDADE: Violação de política de descarte ou logging.")
