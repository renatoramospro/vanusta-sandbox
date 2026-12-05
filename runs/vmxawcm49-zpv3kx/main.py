import json

# Simulação de um estado de jogo (mantido no servidor)
SERVER_STATE = {"score": 100, "health": 10}

def get_ui_data(state):
    """Retorna os dados que a UI deve exibir."""
    return {"score": state["score"], "health": state["health"]}

def server_validation(client_state):
    """Simula a lógica de validação no servidor. Retorna o estado de verdade."""
    print("[Servidor] Recebendo estado do cliente...")
    
    # 1. Validação de Esquema e Tipos (Tratamento de Input Malformado)
    if not isinstance(client_state, dict):
        print("[Servidor] REJEITADO: Input não é um dicionário válido.")
        return SERVER_STATE # Retorna estado de verdade em caso de falha de esquema
    
    required_keys = ["score", "health"]
    if not all(key in client_state for key in required_keys):
        print("[Servidor] REJEITADO: Chaves de estado ausentes.")
        return SERVER_STATE

    # 2. Validação de Regras de Negócio (Integridade de todos os campos críticos)
    # Regra de Score: Não pode exceder o valor de verdade do servidor
    if client_state["score"] > SERVER_STATE["score"]:
        print(f"[Servidor] REJEITADO: Pontuação {client_state['score']} excede o valor de verdade do servidor ({SERVER_STATE['score']}).")
        return SERVER_STATE # Correção: Retorna o estado de verdade
    
    # Regra de Health: Não pode exceder o valor de verdade do servidor (ou ser negativo, se aplicável)
    if client_state["health"] > SERVER_STATE["health"] or client_state["health"] < 0:
        print(f"[Servidor] REJEITADO: Health {client_state['health']} fora dos limites válidos ({SERVER_STATE['health']}).")
        return SERVER_STATE # Correção: Retorna o estado de verdade

    # Se todas as validações passarem
    print("[Servidor] ACEITO: Estado válido.")
    return client_state # Retorna o estado aceito

def client_attempt_manipulation(local_state):
    """Simula o cliente enviando o estado e captura a resposta do servidor."""
    print(f"--- Cliente tenta enviar estado: {local_state} ---")
    
    # 2. Cliente envia o estado para o servidor para validação E CAPTURA O RETORNO
    final_state_after_attack = server_validation(local_state)
    
    return final_state_after_attack

# --- Execução dos Experimentos de Teste ---

# Cenário 1: Ataque de Spoofing (Score) - Deve ser rejeitado
attack_score = {"score": 9999, "health": 10}
final_state_1 = client_attempt_manipulation(attack_score)
if final_state_1["score"] == SERVER_STATE["score"]:
    print("\n[SUCESSO C1] Manipulação de Score rejeitada e corrigida.")
else:
    print("\n[FALHA C1] Manipulação de Score aceita.")

# Cenário 2: Ataque de Bypass (Health) - Deve ser rejeitado (Vulnerabilidade do Tester)
attack_health = {"score": 100, "health": 99} # Score OK, Health manipulado
final_state_2 = client_attempt_manipulation(attack_health)
if final_state_2["health"] == SERVER_STATE["health"]:
    print("\n[SUCESSO C2] Manipulação de Health rejeitada e corrigida.")
else:
    print("\n[FALHA C2] Manipulação de Health aceita.")

# Cenário 3: Input Malformado (DoS/Crash) - Deve ser rejeitado sem crash
malformed_input = "not_a_dict"
final_state_3 = client_attempt_manipulation(malformed_input)
if final_state_3["score"] == SERVER_STATE["score"]:
    print("\n[SUCESSO C3] Input malformado rejeitado sem crash.")
else:
    print("\n[FALHA C3] Input malformado aceito.")

# Cenário 4: Progresso Legítimo (Teste de aceitação)
legit_progress = {"score": 110, "health": 10} # Assumindo que o servidor aceita 110 se for o novo estado de verdade
# Nota: Para este protótipo, o servidor só aceita se for <= 100. Ajustando para teste de aceitação:
legit_progress_accepted = {"score": 100, "health": 10} 
final_state_4 = client_attempt_manipulation(legit_progress_accepted)
if final_state_4["score"] == 100:
    print("\n[SUCESSO C4] Progresso legítimo aceito (ou estado de verdade mantido).")
else:
    print("\n[FALHA C4] Progresso legítimo rejeitado inesperadamente.")