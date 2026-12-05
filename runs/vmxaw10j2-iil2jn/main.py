import json

# Simulação de um estado de jogo (mantido no servidor)
SERVER_STATE = {"score": 100, "health": 10}

def get_ui_data(state):
    """Retorna os dados que a UI deve exibir."""
    return {"score": state["score"], "health": state["health"]}

def server_validation(client_state):
    """Simula a lógica de validação no servidor. Retorna o estado de verdade."""
    print("[Servidor] Recebendo estado do cliente...")
    
    # Regra de Integridade: A pontuação só pode aumentar ou ser igual ao valor real do servidor
    if client_state["score"] > SERVER_STATE["score"]:
        print(f"[Servidor] REJEITADO: Pontuação {client_state['score']} excede o valor de verdade do servidor ({SERVER_STATE['score']}).")
        # Ação de correção: O servidor envia o estado correto de volta
        return SERVER_STATE # Retorna o estado de verdade
    else:
        # Se for igual ou menor (ex: tentativa de rollback), aceita ou ignora
        print("[Servidor] ACEITO: Estado válido ou não alterado.")
        return client_state # Retorna o estado aceito

def client_attempt_manipulation(local_score):
    """Simula o cliente tentando alterar o estado localmente e captura a resposta do servidor."""
    print(f"--- Cliente tenta manipular pontuação para: {local_score} ---")
    
    # 1. Cliente tenta atualizar seu estado local (falha lógica, mas simula a tentativa)
    local_state = {"score": local_score, "health": 10}
    
    # 2. Cliente envia o estado para o servidor para validação E CAPTURA O RETORNO
    final_state_after_attack = server_validation(local_state)
    
    return final_state_after_attack

# --- Execução do Experimento ---

# Cenário 1: Tentativa de Spoofing (Manipulação)
manipulated_score = 9999
# CORREÇÃO: Capturar o retorno da função
final_state_after_attack = client_attempt_manipulation(manipulated_score)

# Verificação de Sucesso: O estado final deve ser o do servidor, não o manipulado
if final_state_after_attack["score"] == SERVER_STATE["score"]:
    print("\n[SUCESSO] A manipulação foi rejeitada e o estado foi corrigido para o valor do servidor.")
else:
    print("\n[FALHA] O estado manipulado foi aceito pelo servidor.")

# Cenário 2: Verificação de Integridade de Asset (Conceitual)
# Para assets visuais (ex: imagem de ícone), o cliente deve verificar o hash local contra um hash conhecido do servidor.
asset_hash_local = "abc123xyz"
asset_hash_server = "abc123xyz" # Assumindo que o servidor fornece o hash correto
if asset_hash_local == asset_hash_server:
    print("[SUCESSO] Hash do asset de UI corresponde. Integridade visual verificada.")
else:
    print("[FALHA] Hash do asset de UI divergente. Possível manipulação visual.")