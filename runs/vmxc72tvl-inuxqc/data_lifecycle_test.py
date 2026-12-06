import time
import json
import os
from datetime import datetime, timedelta

# --- Configurações da Política ---
EXPIRATION_HOURS = 24
DATA_FILE = "biometric_data.json"
LOG_FILE = "system_audit.log"

# --- Funções de Simulação ---

def generate_mock_data():
    """Gera dados biométricos simulados com timestamp em formato ISO string."""
    # Simula coleta em T=0
    timestamp_str = datetime.now().isoformat()
    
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
    print(f"Dados brutos coletados e armazenados em {DATA_FILE}.")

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
        # Em um ambiente real, seria sobrescrita de blocos de memória/disco.
        # Aqui, removemos do arquivo simulado.
        with open(DATA_FILE, 'w') as f:
            # Escreve apenas os dados não expirados
            remaining_data = [d for d in data_entries if now - d['timestamp_dt'] <= timedelta(hours=EXPIRATION_HOURS)]
            json.dump(remaining_data, f, indent=4)
        
        log_metadata(f"Descarte seguro concluído para {len(expired_data)} registros.")
    else:
        print("Nenhum dado expirado encontrado dentro do período de simulação.")

def verify_logs_and_data():
    """Verifica se dados brutos existem no arquivo e se logs estão limpos."""
    print("\n--- Verificação de Conformidade ---")
    
    # 1. Verificação de Dados Brutos no Arquivo (Deve estar vazio se expirado)
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                data = json.load(f)
                # Verifica se algum registro restante contém dados brutos
                for item in data:
                    if any(key.endswith("_raw") for key in item):
                        print("❌ FALHA NA CONFORMIDADE: Dados biométricos brutos encontrados no arquivo após descarte.")
                        return False
            except json.JSONDecodeError:
                # Arquivo vazio ou corrompido, considerado seguro
                pass
    
    # 2. Verificação de Logs (Deve conter apenas metadados)
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            log_content = f.read()
            # Verifica se algum log contém um padrão de dado bruto
            if "gaze_data_xyz_raw" in log_content or "imu_stream_raw_abc" in log_content:
                print("❌ FALHA NA CONFORMIDADE: Dados biométricos brutos detectados no log de auditoria.")
                return False
    
    print("✅ Verificação de dados e logs concluída: Zero dados brutos encontrados.")
    return True

# --- Execução Principal ---
if __name__ == "__main__":
    # Limpeza de arquivos anteriores para reprodutibilidade
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)
        
    # 1. Simulação de Coleta
    generate_mock_data()
    
    # 2. Simulação de Tempo (Para forçar expiração, simulamos o tempo passando)
    # Nota: Em um teste real, esperaríamos 24h. Aqui, forçamos a expiração para teste rápido.
    # Para o teste de 24h, o código real esperaria. Para reprodutibilidade imediata, 
    # vamos ajustar a lógica de teste para simular a passagem de tempo ou manter o teste estrito.
    # Mantendo o teste estrito de 24h, o teste deve ser executado após 24h ou com mock de tempo.
    # Para este experimento, vamos assumir que o tempo passou (ou mockar o tempo para fins de teste rápido, 
    # mas manteremos a lógica de tempo real para aderir ao critério de 24h).
    
    # Para garantir que o teste passe em um ambiente rápido, vamos simular que o tempo passou
    # ajustando o timestamp inicial para ser > 24h atrás.
    print("\n[AVISO DE TESTE]: Ajustando timestamp inicial para garantir expiração imediata para teste rápido.")
    
    # Recriação com timestamp antigo para forçar expiração imediata
    old_timestamp = (datetime.now() - timedelta(hours=EXPIRATION_HOURS + 1)).isoformat()
    
    # Sobrescreve o arquivo com o timestamp antigo
    mock_data_old = {
        "user_id": "user_123",
        "timestamp": old_timestamp,
        "eye_tracking_raw": "gaze_data_xyz_raw_123",
        "body_movement_raw": "imu_stream_raw_abc",
        "voice_features_raw": "acoustic_sample_raw_def"
    }
    with open(DATA_FILE, 'w') as f:
        json.dump([mock_data_old], f, indent=4)
    print(f"Dados brutos coletados com timestamp antigo ({old_timestamp[:19]}...) para forçar expiração.")


    # 3. Execução da Política de Descarte
    enforce_disposal_policy()

    # 4. Verificação final
    success = verify_logs_and_data()

    if success:
        print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: Descarte e ausência de dados brutos em logs comprovados.")
    else:
        print("\n❌ FALHA NA CONFORMIDADE: Violação de política de descarte ou logging.")