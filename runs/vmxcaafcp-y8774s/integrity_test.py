import hmac
import hashlib
import json
import time

# Chave secreta compartilhada entre cliente e servidor
SECRET_KEY = b"super_secret_game_key_123"

def generate_mac(data: dict, key: bytes) -> str:
    """Gera o HMAC para os dados serializados."""
    # Serializa os dados de forma determinística (ordem das chaves)
    serialized_data = json.dumps(data, sort_keys=True).encode('utf-8')
    mac = hmac.new(key, serialized_data, hashlib.sha256).hexdigest()
    return mac

def validate_packet(data: dict, received_mac: str, key: bytes) -> bool:
    """Valida o MAC recebido contra o MAC gerado pelo servidor."""
    expected_mac = generate_mac(data, key)
    # Usar compare_digest para prevenir ataques de tempo
    return hmac.compare_digest(expected_mac, received_mac)

def simulate_game_logic_validation(state: dict) -> bool:
    """Simula a validação de regras de negócio no servidor (ex: limites do mapa)."""
    # Regra: Posição X deve estar entre 0 e 100
    if state.get("position", [0, 0])[0] < 0 or state.get("position", [0, 0])[0] > 100:
        return False
    return True

# --- Simulação ---

# 1. Estado Válido (Cliente envia corretamente)
valid_state = {"player_id": 1, "position": [50, 50], "sequence": 1}
valid_mac = generate_mac(valid_state, SECRET_KEY)

# 2. Estado Manipulado (Cliente tenta trapacear)
manipulated_state = {"player_id": 1, "position": [500, 500], "sequence": 2} # Posição fora do limite
# O MAC é gerado sobre o estado manipulado, mas o servidor espera o MAC do estado VÁLIDO
manipulated_mac_attempt = generate_mac(manipulated_state, SECRET_KEY)

print("--- Teste de Integridade (MAC) ---")
# Teste 1: Pacote Válido
is_valid_mac = validate_packet(valid_state, valid_mac, SECRET_KEY)
print(f"MAC do estado válido OK: {is_valid_mac}")

# Teste 2: Pacote Manipulado (MAC correto para o estado errado)
# O protocolo deve falhar na validação de REGRA DE NEGÓCIO, mesmo que o MAC seja válido para o payload enviado.
is_valid_mac_manipulated = validate_packet(manipulated_state, manipulated_mac_attempt, SECRET_KEY)
print(f"MAC do estado manipulado OK: {is_valid_mac_manipulated}")

print("\n--- Teste de Validação de Regras de Negócio (Servidor) ---")
# Teste 3: Validação de Regra de Negócio no estado manipulado
is_logic_valid = simulate_game_logic_validation(manipulated_state)
print(f"Estado manipulado passa na lógica do servidor: {is_logic_valid}")

# Resultado final de segurança: O estado só é aceito se AMBOS forem True
accepted_valid = is_valid_mac and simulate_game_logic_validation(valid_state)
accepted_manipulated = is_valid_mac_manipulated and simulate_game_logic_validation(manipulated_state)

print("\n--- Conclusão do Protocolo ---")
print(f"Estado Válido Aceito: {accepted_valid}")
print(f"Estado Manipulado Aceito: {accepted_manipulated}")

# Verificação de sucesso: O estado manipulado deve ser rejeitado (False)
assert accepted_manipulated == False
assert accepted_valid == True
print("\nTeste de integridade concluído com sucesso: Manipulação detectada.")