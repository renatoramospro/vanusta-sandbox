import json

# Estado Desejado (IaC)
desired_state = {
    "resource_id": "instance-123",
    "tag_environment": "staging",
    "size": "t2.micro"
}

# Estado Real (Cloud API) - Simula drift (tag alterada manualmente)
actual_state_drifted = {
    "resource_id": "instance-123",
    "tag_environment": "production_override",  # <-- DRIFT AQUI
    "size": "t2.micro"
}

# Estado Real (Cloud API) - Sem drift
actual_state_clean = {
    "resource_id": "instance-123",
    "tag_environment": "staging",
    "size": "t2.micro"
}

def detect_drift(desired, actual):
    """Compara os estados e retorna True se houver drift."""
    return desired != actual

def remediate_drift(desired, actual):
    """Simula a aplicação do IaC para corrigir o drift."""
    print(f"--- INICIANDO REMEDIAÇÃO: Corrigindo {actual['resource_id']} ---")
    # Simulação de sucesso da aplicação do IaC
    print("✅ Remediação concluída. Estado real agora corresponde ao desejado.")
    return desired

# --- Teste 1: Detecção de Drift ---
drift_detected = detect_drift(desired_state, actual_state_drifted)
print(f"Teste 1 (Drift): Drift detectado? {drift_detected}")

if drift_detected:
    # --- Teste 2: Remediação ---
    remediated_state = remediate_drift(desired_state, actual_state_drifted)
    
    # Verificação Pós-Remediação
    drift_after_remediation = detect_drift(remediated_state, actual_state_drifted) # Comparando o estado corrigido com o estado *originalmente* driftado (para ver se a correção funcionou)
    print(f"Teste 2 (Pós-Remediação): Drift persistente? {drift_after_remediation}")

# --- Teste 3: Sem Drift ---
drift_clean = detect_drift(desired_state, actual_state_clean)
print(f"Teste 3 (Limpo): Drift detectado? {drift_clean}")

# Garantir que o experimento termina com código 0
assert drift_detected == True
assert drift_after_remediation == False
assert drift_clean == False
print("\n✅ Todos os testes de simulação passaram com sucesso.")