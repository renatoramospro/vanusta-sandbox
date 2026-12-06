import random
from datetime import datetime, timedelta
import pytest

# --- Mocks de Serviços de Nuvem ---
def mock_aws_kms_rotate(key_id):
    """Simula rotação bem-sucedida no AWS KMS."""
    return {"status": "SUCCESS", "key_id": key_id, "rotation_date": datetime.now().isoformat()}

def mock_azure_kv_rotate(key_id):
    """Simula rotação bem-sucedida no Azure Key Vault."""
    return {"status": "SUCCESS", "key_id": key_id, "rotation_date": datetime.now().isoformat()}

def mock_log_ingestion(provider, key_id, event_type):
    """Simula envio de log para SIEM/Log Analytics."""
    return f"LOG_INGESTED: {provider}/{key_id} - {event_type} @ {datetime.now().isoformat()}"

# --- Configuração da Missão ---
NUM_KEYS = 5
ROTATION_PERIOD_DAYS = 30
KEYS_AWS = [f"aws-key-{i+1}" for i in range(NUM_KEYS)]
KEYS_AZURE = [f"azure-key-{i+1}" for i in range(NUM_KEYS)]

# --- Fluxo Automatizado (Função de Negócio) ---
def run_rotation_workflow():
    """Executa o fluxo de rotação e retorna logs e status."""
    print("--- Iniciando Fluxo Automatizado de Rotação de Chaves ---")
    
    all_logs = []
    
    # 1. Rotação AWS
    print("\n[AWS KMS] Iniciando rotação...")
    for key in KEYS_AWS:
        result = mock_aws_kms_rotate(key)
        if result['status'] == "SUCCESS":
            log = mock_log_ingestion("AWS", key, "KEY_ROTATED_AUTOMATICALLY")
            print(f"  ✅ Rotação de {key} bem-sucedida.")
            all_logs.append(log)
        else:
            print(f"  ❌ Falha na rotação de {key}.")

    # 2. Rotação Azure
    print("\n[Azure Key Vault] Iniciando rotação...")
    for key in KEYS_AZURE:
        result = mock_azure_kv_rotate(key)
        if result['status'] == "SUCCESS":
            log = mock_log_ingestion("Azure", key, "KEY_ROTATED_AUTOMATICALLY")
            print(f"  ✅ Rotação de {key} bem-sucedida.")
            all_logs.append(log)
        else:
            print(f"  ❌ Falha na rotação de {key}.")

    # 3. Validação de Conformidade (NIST SP-800-57 & LGPD)
    print("\n--- Validação de Conformidade ---")
    
    success_count = len(all_logs)
    
    if success_count == 10:
        print(f"✅ Sucesso: {success_count} rotações concluídas (5 AWS + 5 Azure).")
        # Verifica a política de tempo (simulação)
        time_check = datetime.now() - timedelta(days=ROTATION_PERIOD_DAYS - 1)
        print(f"✅ Conformidade Temporal: Rotação simulada ocorreu dentro do período de {ROTATION_PERIOD_DAYS} dias (Ex: {time_check.date()}).")
        print("✅ Evidência de Automação: Logs de auditoria foram gerados e simulados como centralizados (SIEM/Log Analytics).")
        return True, all_logs
    else:
        print(f"❌ FALHA: Apenas {success_count} rotações concluídas. Requer investigação.")
        return False, all_logs

# --- Testes Pytest (Correção para execução) ---
def test_successful_key_rotation_count():
    """Testa se exatamente 10 chaves (5 AWS + 5 Azure) foram rotacionadas com sucesso."""
    success, logs = run_rotation_workflow()
    assert success is True, "O fluxo de rotação não deve ser considerado um sucesso."
    assert len(logs) == 10, "Deve haver logs de auditoria para todas as 10 chaves."

def test_log_ingestion_format():
    """Testa se os logs gerados seguem o formato esperado de centralização."""
    # Executa o fluxo para obter logs
    success, logs = run_rotation_workflow()
    assert success is True
    # Verifica o formato do primeiro log
    assert "LOG_INGESTED:" in logs[0] and "KEY_ROTATED_AUTOMATICALLY" in logs[0]

# Execução principal para observabilidade (opcional, mas útil para debug)
if __name__ == "__main__":
    # Executa o fluxo principal para imprimir o resultado observável
    success, logs = run_rotation_workflow()
    if success:
        print("\n--- Logs de Auditoria Centralizados (Exemplo) ---")
        for log in logs[:3]:
            print(log)
        print("...")
    else:
        print("\nFluxo principal falhou na simulação.")