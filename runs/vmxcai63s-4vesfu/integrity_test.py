import hmac
import hashlib
import json
import pytest

# Chave secreta compartilhada entre cliente e servidor
SECRET_KEY = b"super_secret_game_key_123"

def generate_mac(data: dict, key: bytes) -> str:
    """Gera o HMAC para os dados serializados de forma determinística."""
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

# --- Testes Pytest ---

def test_valid_packet_integrity():
    """Testa um pacote válido: MAC correto E lógica de negócio OK."""
    valid_state = {"player_id": 1, "position": [50, 50], "sequence": 1}
    valid_mac = generate_mac(valid_state, SECRET_KEY)
    
    is_mac_valid = validate_packet(valid_state, valid_mac, SECRET_KEY)
    is_logic_valid = simulate_game_logic_validation(valid_state)
    
    assert is_mac_valid == True, "MAC de pacote válido falhou a validação."
    assert is_logic_valid == True, "Lógica de negócio falhou em estado válido."

def test_manipulated_mac_detection():
    """Testa manipulação de dados: MAC incorreto."""
    original_state = {"player_id": 1, "position": [50, 50], "sequence": 1}
    original_mac = generate_mac(original_state, SECRET_KEY)
    
    # Tentativa de manipulação: alterando o MAC
    manipulated_mac_attempt = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    
    is_mac_valid = validate_packet(original_state, manipulated_mac_attempt, SECRET_KEY)
    
    # O MAC deve ser detectado como inválido
    assert is_mac_valid == False, "MAC manipulado foi aceito indevidamente."

def test_logic_violation_detection():
    """Testa manipulação de estado: MAC correto, mas viola regra de negócio (posição fora do limite)."""
    # O cliente envia um estado fora dos limites, mas com o MAC correto para *aquele* payload.
    manipulated_state = {"player_id": 1, "position": [500, 500], "sequence": 2}
    # O MAC é gerado corretamente para o payload [500, 500]
    manipulated_mac_correct = generate_mac(manipulated_state, SECRET_KEY)
    
    is_mac_valid = validate_packet(manipulated_state, manipulated_mac_correct, SECRET_KEY)
    is_logic_valid = simulate_game_logic_validation(manipulated_state)
    
    # O MAC é válido, mas a lógica do servidor deve rejeitar
    assert is_mac_valid == True, "MAC de estado manipulado (mas válido) falhou."
    assert is_logic_valid == False, "Estado violando regra de negócio foi aceito."

def test_protocol_acceptance_logic():
    """Testa a regra final: Aceite = MAC_OK AND Lógica_OK."""
    # Caso 1: Válido (MAC OK, Lógica OK)
    valid_state = {"player_id": 1, "position": [50, 50], "sequence": 1}
    valid_mac = generate_mac(valid_state, SECRET_KEY)
    accepted_valid = validate_packet(valid_state, valid_mac, SECRET_KEY) and simulate_game_logic_validation(valid_state)
    assert accepted_valid == True, "Estado válido foi rejeitado pelo protocolo."

    # Caso 2: Manipulado (MAC OK, Lógica FALHA) - O mais crítico
    manipulated_state = {"player_id": 1, "position": [500, 500], "sequence": 2}
    manipulated_mac_correct = generate_mac(manipulated_state, SECRET_KEY)
    accepted_manipulated = validate_packet(manipulated_state, manipulated_mac_correct, SECRET_KEY) and simulate_game_logic_validation(manipulated_state)
    assert accepted_manipulated == False, "Estado manipulado (lógica violada) foi aceito indevidamente."

# Execução esperada: pytest deve rodar todos os 4 testes e terminar com código 0.