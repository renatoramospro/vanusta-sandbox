import time
import json
import os
from datetime import datetime, timedelta
import pytest # Importa pytest para estruturar testes

# --- Configurações da Política ---
EXPIRATION_HOURS = 24
DATA_FILE = "biometric_data.json"
LOG_FILE = "system_audit.log"

# --- Funções de Simulação (Mantidas para setup) ---

def generate_mock_data(timestamp_offset_hours=0):
    """Gera dados biométricos simulados com timestamp em formato ISO string."""
    # Calcula o timestamp com o offset desejado
    timestamp_dt = datetime.now() - timedelta(hours=timestamp_offset_hours)
    timestamp_str = timestamp_dt.isoformat()
    
    # Dados brutos sensíveis (Eye Tracking, Movimento, Voz)
    mock_data = {
        "user_id": "user_123",
        "timestamp": timestamp_str,
        "eye_tracking_raw": "gaze_data_xyz_raw_123", # Dado bruto sensível
        "body_movement_raw": "imu_stream_raw_abc",    # Dado bruto sensível
        "voice_features_raw": "acoustic_sample_raw_def" # Dado bruto sensível
    }
    
    # Salva no arquivo JSON
    with open(DATA_FILE, 'w') as f:
        json.dump([mock_data], f, indent=4)
    print(f"Dados brutos coletados com offset de {timestamp_offset_hours}h em {DATA_FILE}.")

def log_metadata(message):
    """Registra apenas metadados no log de auditoria, nunca dados brutos."""
    timestamp = datetime.now().isoformat()
    log_entry = f"[{timestamp}] METADATA: {message}\n"
    with open(LOG_FILE, 'a') as f:
        f.write(log_entry)

def load_data_with_conversion():
    """Carrega dados do JSON e CONVERTE timestamps de string para datetime."""
    if not os.path.exists(DATA_FILE):
        return []
    
    with open(DATA_FILE, 'r') as f:
        data = json.load(f)
    
    # CORREÇÃO CRÍTICA: Converter a string de timestamp para objeto datetime
    converted_data = []
    for entry in data:
        try:
            # Usa fromisoformat para garantir compatibilidade com ISO 8601
            entry['timestamp_dt'] = datetime.fromisoformat(entry['timestamp'])
            converted_data.append(entry)
        except ValueError:
            print(f"Erro ao converter timestamp: {entry['timestamp']}")
            continue
            
    return converted_data

def enforce_disposal_policy():
    """Implementa a política de descarte após EXPIRATION_HOURS."""
    print("\n--- Iniciando política de descarte (Simulação 24h) ---")
    
    # Carrega dados já convertidos
    data_entries = load_data_with_conversion()
    
    if not data_entries:
        print("Nenhum dado encontrado para processamento.")
        return

    now = datetime.now()
    
    # Filtra dados expirados usando o objeto datetime
    expired_data = [d for d in data_entries if now - d['timestamp_dt'] > timedelta(hours=EXPIRATION_HOURS)]
    
    if expired_data:
        print(f"Encontrados {len(expired_data)} registros expirados. Executando zero-ization...")
        
        # Simulação de Zero-ization (remoção lógica e física)
        # Mantemos apenas os dados não expirados
        retained_data = [d for d in data_entries if now - d['timestamp_dt'] <= timedelta(hours=EXPIRATION_HOURS)]
        
        with open(DATA_FILE, 'w') as f:
            json.dump(retained_data, f, indent=4)
        
        print(f"Descarte concluído. {len(retained_data)} registros retidos.")
    else:
        print("Nenhum dado expirado encontrado para descarte.")

def verify_logs_and_data():
    """Verifica se dados brutos existem no arquivo e se logs contêm apenas metadados."""
    
    # 1. Verificação de dados brutos no arquivo
    data_entries = load_data_with_conversion()
    if data_entries:
        # Verifica se algum campo bruto sensível ainda existe em qualquer registro
        for entry in data_entries:
            if any(key.endswith("_raw") for key in entry):
                print("❌ FALHA DE SEGURANÇA: Dados biométricos brutos encontrados no arquivo de dados.")
                return False
    
    # 2. Verificação de logs
    if not os.path.exists(LOG_FILE):
        print("❌ FALHA DE SEGURANÇA: Arquivo de log não encontrado.")
        return False
        
    with open(LOG_FILE, 'r') as f:
        log_content = f.read()
        # Verifica se alguma linha de log contém um padrão de dado bruto sensível
        if any(key.endswith("_raw") for key in ["eye_tracking_raw", "body_movement_raw", "voice_features_raw"]):
            if any(key in log_content for key in ["gaze_data_xyz_raw_123", "imu_stream_raw_abc", "acoustic_sample_raw_def"]):
                print("❌ FALHA DE SEGURANÇA: Dados biométricos brutos encontrados no log de auditoria.")
                return False
    
    print("✅ VERIFICAÇÃO OK: Dados brutos ausentes em arquivo e logs.")
    return True

# --- Testes Pytest Estruturados ---

def test_data_collection_and_logging():
    """Testa a coleta inicial e garante que apenas metadados são logados."""
    # Setup: Limpa arquivos
    if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
    if os.path.exists(LOG_FILE): os.remove(LOG_FILE)
    
    # Ação: Coleta e Log
    generate_mock_data(timestamp_offset_hours=0)
    log_metadata("Dados de sessão iniciados para user_123.")
    
    # Assert: Verifica se o log não contém dados brutos
    with open(LOG_FILE, 'r') as f:
        log_content = f.read()
    assert "gaze_data_xyz_raw_123" not in log_content, "Dados brutos não devem estar no log."
    
    # Assert: Verifica se o arquivo de dados existe
    assert os.path.exists(DATA_FILE), "Arquivo de dados não foi criado."

def test_disposal_policy_enforcement():
    """Testa se a política de descarte remove dados brutos após o período de expiração."""
    # Setup: Limpa arquivos
    if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
    if os.path.exists(LOG_FILE): os.remove(LOG_FILE)
    
    # Ação: Coleta com timestamp antigo (garante expiração imediata para teste rápido)
    generate_mock_data(timestamp_offset_hours=EXPIRATION_HOURS + 1)
    
    # Ação: Aplica a política de descarte
    enforce_disposal_policy()
    
    # Assert: Verifica se o arquivo de dados está vazio ou não existe (após zero-ization)
    data_entries = load_data_with_conversion()
    assert len(data_entries) == 0, "Dados brutos não foram descartados após expiração."

def test_full_lifecycle_compliance():
    """Testa o ciclo completo: coleta -> descarte -> verificação de conformidade."""
    # Setup: Limpa arquivos
    if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
    if os.path.exists(LOG_FILE): os.remove(LOG_FILE)
    
    # Ação 1: Coleta (com timestamp antigo para forçar descarte)
    generate_mock_data(timestamp_offset_hours=EXPIRATION_HOURS + 1)
    log_metadata("Início do ciclo de vida.")
    
    # Ação 2: Descarte
    enforce_disposal_policy()
    
    # Ação 3: Verificação final
    success = verify_logs_and_data()
    
    # Assert: O critério de sucesso deve ser atingido
    assert success, "O ciclo de vida não atendeu aos requisitos de descarte e logging."

# Limpeza final após todos os testes
def teardown():
    if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
    if os.path.exists(LOG_FILE): os.remove(LOG_FILE)

# Garante que a limpeza ocorra após a execução dos testes
@pytest.fixture(scope="session", autouse=True)
def setup_and_teardown():
    yield
    teardown()