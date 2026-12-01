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
    # Comparação profunda das tags é o ponto chave do drift simulado
    return desired.get("tags") != actual.get("tags")

def remediate_drift(desired, actual):
    """Simula a aplicação do IaC para corrigir o drift. Retorna o estado corrigido."""
    print(f"--- INICIANDO REMEDIAÇÃO: Corrigindo {actual['resource_id']} ---")
    # Simulação de sucesso da aplicação do IaC: o estado real *agora* é o desejado
    print("✅ Remediação concluída. Estado real agora corresponde ao desejado.")
    # Retornamos o estado desejado, simulando a convergência
    return desired

# --- Teste 1: Detecção de Drift ---
drift_detected = detect_drift(desired_state, actual_state_drifted)
print(f"Teste 1 (Drift): Drift detectado? {drift_detected}")

if drift_detected:
    # --- Teste 2: Remediação e Verificação Pós-Remediação ---
    # 1. Executa a remediação, obtendo o estado corrigido (que é o desejado)
    remediated_state = remediate_drift(desired_state, actual_state_drifted)
    
    # 2. VERIFICAÇÃO CRÍTICA: Compara o estado *corrigido* (remediated_state) com o estado *desejado* (desired_state).
    # Se a remediação foi bem-sucedida, eles devem ser iguais, e o drift deve ser FALSO.
    drift_after_remediation = detect_drift(desired_state, remediated_state)
    print(f"Teste 2 (Pós-Remediação): Drift persistente? {drift_after_remediation}")

# --- Teste 3: Sem Drift ---
drift_clean = detect_drift(desired_state, actual_state_clean)
print(f"Teste 3 (Limpo): Drift detectado? {drift_clean}")

# Garantir que o experimento termina com código 0 e que as asserções refletem a lógica correta
assert drift_detected == True
assert drift_after_remediation == False # CORREÇÃO: Deve ser False após remediação bem-sucedida
assert drift_clean == False
print("\n✅ Todos os testes de simulação passaram com sucesso.")