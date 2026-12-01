import pytest
import json

# Estados simulados
desired_state = {
    "resource_id": "instance-123",
    "tags": {"Environment": "Staging", "Owner": "DevOps"},
    "size": "t2.medium"
}

# Estado real com drift (Tag incorreta)
actual_state_drifted = {
    "resource_id": "instance-123",
    "tags": {"Environment": "Production", "Owner": "DevOps"}, # Drift aqui
    "size": "t2.medium"
}

# Estado real limpo (Corresponde ao desejado)
actual_state_clean = {
    "resource_id": "instance-123",
    "tags": {"Environment": "Staging", "Owner": "DevOps"},
    "size": "t2.medium"
}

def detect_drift(desired, actual):
    """Compara os estados e retorna True se houver drift."""
    # Para simular robustez, usamos comparação de dicionário, mas reconhecemos a limitação
    # de listas aninhadas, que exigiria deepdiff/recursão.
    return desired.get("tags") != actual.get("tags")

def remediate_drift(desired, actual):
    """Simula a aplicação do IaC para corrigir o drift. Retorna o estado corrigido."""
    # Simulação de sucesso da aplicação do IaC: o estado real *agora* é o desejado
    return desired

# --- Testes Pytest ---

def test_01_drift_detection_success():
    """Testa se o drift é detectado corretamente no cenário de tag alterada."""
    drift_detected = detect_drift(desired_state, actual_state_drifted)
    assert drift_detected == True

def test_02_drift_detection_clean():
    """Testa se o drift NÃO é detectado quando o estado é limpo."""
    drift_detected = detect_drift(desired_state, actual_state_clean)
    assert drift_detected == False

def test_03_remediation_and_post_check_success():
    """Testa o ciclo completo: Detecção -> Remediação -> Verificação de Convergência."""
    # 1. Confirma que há drift antes da remediação
    assert detect_drift(desired_state, actual_state_drifted) == True
    
    # 2. Executa a remediação
    remediated_state = remediate_drift(desired_state, actual_state_drifted)
    
    # 3. VERIFICAÇÃO CRÍTICA: O estado corrigido deve ser idêntico ao desejado.
    drift_after_remediation = detect_drift(desired_state, remediated_state)
    
    # Se a remediação foi bem-sucedida, o drift deve ser FALSO.
    assert drift_after_remediation == False

# Cenário de Borda (Simulação de falha de remediação)
def test_04_remediation_failure_detection():
    """Testa o caso onde a remediação falha em convergir (ex: permissão negada)."""
    # Simula um estado corrigido que ainda não é o desejado
    failed_remediated_state = {
        "resource_id": "instance-123",
        "tags": {"Environment": "Staging", "Owner": "DevOps_Partial"}, # Falha parcial
        "size": "t2.medium"
    }
    
    drift_after_failure = detect_drift(desired_state, failed_remediated_state)
    
    # Se a remediação falhou, o drift DEVE persistir (True).
    assert drift_after_failure == True