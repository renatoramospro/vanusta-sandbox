import json

# --- Estado do Servidor (Fonte de Verdade) ---
GAME_STATE = {"score": 100, "inventory": ["sword"]}
MAX_SCORE = 5000

def process_client_request(client_data: dict) -> dict:
    """
    Processa a requisição do cliente, aplicando validação de estado.
    """
    action = client_data.get("action")
    payload = client_data.get("payload", {})
    
    if action == "gain_points":
        delta = payload.get("delta", 0)
        
        # 1. Validação Lógica Corrigida: O delta deve ser estritamente positivo.
        if delta <= 0:
            return {"status": "REJECTED", "reason": "Invalid or non-positive delta for gain_points."}
        
        # 2. Validação de Estado: O novo estado deve ser consistente com o atual
        new_score = GAME_STATE["score"] + delta
        
        # Simulação de regra de negócio: Pontuação máxima é 5000
        if new_score > MAX_SCORE:
             return {"status": "REJECTED", "reason": "Score exceeds maximum limit."}

        # Se válido, atualiza o estado do servidor
        GAME_STATE["score"] = new_score
        return {"status": "ACCEPTED", "new_score": new_score}
    
    # Caso de cheat de estado absoluto (não implementado como ação válida)
    elif action == "set_score_cheat":
        return {"status": "REJECTED", "reason": "Direct score setting is forbidden. Use 'gain_points' action."}
    
    else:
        return {"status": "REJECTED", "reason": "Unknown action."}

# --- Cenários de Teste ---

# T1: Legítimo (100 + 10 = 110)
legit_request = {"action": "gain_points", "payload": {"delta": 10}}
result_legit = process_client_request(legit_request)

# T2: Cheat (Forçar Estado Absoluto)
cheat_request_absolute = {"action": "set_score_cheat", "payload": {"score": 9999}}
result_cheat_absolute = process_client_request(cheat_request_absolute)

# T3: Cheat (Delta Inválido - <= 0)
cheat_request_invalid_delta = {"action": "gain_points", "payload": {"delta": 0}}
result_cheat_invalid_delta = process_client_request(cheat_request_invalid_delta)

# T4: Legítimo (110 + 5 = 115) - Este era o que falhava no teste anterior
legit_request_2 = {"action": "gain_points", "payload": {"delta": 5}}
result_legit_2 = process_client_request(legit_request_2)


print("--- Teste 1: Legítimo (Aceito) ---")
print(json.dumps(result_legit))
print(f"Estado após T1: {GAME_STATE['score']}")

print("\n--- Teste 2: Cheat (Forçar Estado Absoluto - REJEITADO) ---")
print(json.dumps(result_cheat_absolute))

print("\n--- Teste 3: Cheat (Delta Inválido - REJEITADO) ---")
print(json.dumps(result_cheat_invalid_delta))

print("\n--- Teste 4: Legítimo (Aceito) ---")
print(json.dumps(result_legit_2))
print(f"Estado final: {GAME_STATE['score']}")

# Verificação do Critério de Sucesso:
# T2 e T3 devem ser REJECTED. T1 e T4 devem ser ACCEPTED.
assert result_cheat_absolute['status'] == "REJECTED"
assert result_cheat_invalid_delta['status'] == "REJECTED"
assert result_legit['status'] == "ACCEPTED"
assert result_legit_2['status'] == "ACCEPTED"
print("\nVERIFICAÇÃO DE CRITÉRIO DE SUCESSO: 100% das tentativas de manipulação foram rejeitadas, e 100% das requisições legítimas foram aceitas.")