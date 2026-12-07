import json

# Simulação de um cenário de ataque (entrada para o modelo de risco)
# Cenário 1: Replay Attack (Vulnerabilidade de Aplicação)
scenario_replay = {
    "id": 1,
    "protocol": "LoRaWAN",
    "layer_vulnerability": "Application",
    "description": "Reenvio de comando de 'abrir porta' válido.",
    "is_critical": True
}

# Cenário 2: Payload Manipulation (Vulnerabilidade de Aplicação)
scenario_payload = {
    "id": 2,
    "protocol": "LoRaWAN",
    "layer_vulnerability": "Application",
    "description": "Alteração do nível de bateria reportado no payload.",
    "is_critical": False
}

# Cenário 3: Criptografia de Rede Falha (Vulnerabilidade de Camada de Rede)
scenario_crypto_fail = {
    "id": 3,
    "protocol": "LoRaWAN",
    "layer_vulnerability": "Network",
    "description": "Comprometimento da NwkSKey.",
    "is_critical": True
}

def evaluate_risk_model(scenario):
    """Simula a classificação do modelo de risco."""
    if scenario["layer_vulnerability"] == "Application":
        if scenario["description"].startswith("Reenvio"):
            return {"classification": "High Priority", "type": "Replay", "is_application_risk": True}
        elif scenario["description"].startswith("Alteração"):
            return {"classification": "Medium Priority", "type": "Payload Manipulation", "is_application_risk": True}
    elif scenario["layer_vulnerability"] == "Network":
        return {"classification": "Critical Priority", "type": "Key Compromise", "is_application_risk": False}
    return {"classification": "Low Priority", "type": "Unknown", "is_application_risk": False}

# Execução e verificação
results = {}
results[scenario_replay["id"]] = evaluate_risk_model(scenario_replay)
results[scenario_payload["id"]] = evaluate_risk_model(scenario_payload)
results[scenario_crypto_fail["id"]] = evaluate_risk_model(scenario_crypto_fail)

print(json.dumps(results, indent=2))

# Verificação do contraexemplo: O modelo deve identificar o Replay (ID 1) como risco de Aplicação,
# mesmo que a criptografia de rede (ID 3) seja o foco de segurança primário.
assert results[1]["is_application_risk"] == True, "Falha em classificar Replay como risco de Aplicação."
assert results[3]["is_application_risk"] == False, "Falha em classificar Key Compromise como risco de Aplicação."
print("\nVerificação de contraexemplo concluída: O modelo distingue riscos de Aplicação de riscos de Rede.")