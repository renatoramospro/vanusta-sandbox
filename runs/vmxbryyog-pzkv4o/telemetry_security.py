import os
import json
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes

# CORREÇÃO 1: Chave AES-256 (32 bytes)
SHARED_KEY = os.urandom(32) 
NONCE_SIZE = 12 # Tamanho recomendado para AES-GCM

# Simulação de estado de servidor para prevenção de replay (necessário para teste)
# Em produção, este seria um DB/Cache persistente.
SERVER_SEQUENCE_STATE = {} 

def encrypt_and_tag(data_dict: dict, key: bytes) -> tuple[bytes, bytes, bytes]:
    """Criptografa os dados, gerando nonce, ciphertext e tag."""
    # Serializa o dicionário, incluindo metadados de segurança (seq/timestamp)
    data_bytes = json.dumps(data_dict).encode('utf-8')
    
    nonce = os.urandom(NONCE_SIZE)
    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=default_backend())
    encryptor = cipher.encryptor()
    
    # AAD autentica metadados de protocolo (ex: ID do jogo)
    aad = b"game_telemetry_v1" 
    encryptor.authenticate_additional_data(aad)
    
    ciphertext = encryptor.update(data_bytes) + encryptor.finalize()
    tag = encryptor.tag
    
    # Retorna nonce, ciphertext + tag, e AAD
    return nonce, ciphertext + tag, aad

def decrypt_and_verify(nonce: bytes, ciphertext_with_tag: bytes, aad: bytes, key: bytes, expected_sequence: int) -> dict | None:
    """Descriptografa e verifica a integridade E a sequência."""
    try:
        cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=default_backend())
        decryptor = cipher.decryptor()
        
        # AAD deve ser o mesmo usado na criptografia
        decryptor.authenticate_additional_data(aad)
        
        plaintext = decryptor.update(ciphertext_with_tag) + decryptor.finalize()
        
        data_dict = json.loads(plaintext.decode('utf-8'))
        
        # CORREÇÃO 3: Validação de Sequência (Prevenção de Replay)
        if data_dict.get("sequence", 0) <= SERVER_SEQUENCE_STATE.get("player_id", 0):
            print(f"⚠️ REJEITADO: Replay detectado. Sequência recebida {data_dict.get('sequence')} <= Estado {SERVER_SEQUENCE_STATE.get('player_id')}")
            return None
            
        # Atualiza o estado do servidor
        SERVER_SEQUENCE_STATE["player_id"] = data_dict["sequence"]
        
        return data_dict
        
    except Exception as e:
        # Captura falha de integridade (tag incorreta) ou formato inválido
        # print(f"❌ FALHA DE VERIFICAÇÃO: {e}") # Ocultar detalhes em produção
        return None

# --- Definição de Payloads ---
VALID_PAYLOAD = {"player_id": 1, "score": 100, "sequence": 1}
ADULTERATED_PAYLOAD = {"player_id": 1, "score": 999, "sequence": 2} # Diferente de válido, mas não adulterado em trânsito
ADULTERATED_IN_TRANSIT_PAYLOAD = {"player_id": 1, "score": 100, "sequence": 3} # Usado para simular adulteração de bytes

# --- Execução do Teste ---
print("--- Teste 1: Payload Válido (Sequência 1) ---")
nonce_valid, encrypted_valid, aad_test = encrypt_and_tag(VALID_PAYLOAD, SHARED_KEY)
received_valid = decrypt_and_verify(nonce_valid, encrypted_valid, aad_test, SHARED_KEY, 1)

if received_valid is not None and received_valid.get("score") == 100:
    print("✅ SUCESSO: Payload Válido foi aceito e verificado corretamente.")
else:
    print("❌ FALHA CRÍTICA: Payload Válido foi rejeitado.")

# --- Teste 2: Payload Válido (Sequência 2) - Teste de Aceitação Contínua ---
print("\n--- Teste 2: Payload Válido (Sequência 2) ---")
VALID_PAYLOAD_2 = {"player_id": 1, "score": 101, "sequence": 2}
nonce_valid_2, encrypted_valid_2, _ = encrypt_and_tag(VALID_PAYLOAD_2, SHARED_KEY)
received_valid_2 = decrypt_and_verify(nonce_valid_2, encrypted_valid_2, aad_test, SHARED_KEY, 2)

if received_valid_2 is not None and received_valid_2.get("score") == 101:
    print("✅ SUCESSO: Payload Válido (Seq 2) foi aceito e verificado corretamente.")
else:
    print("❌ FALHA CRÍTICA: Payload Válido (Seq 2) foi rejeitado.")

# --- Teste 3: Envio Adulterado em Trânsito (Integridade) ---
print("\n--- Teste 3: Payload Adulterado em Trânsito (Integridade) ---")
nonce_adulterated, encrypted_adulterated, aad_test = encrypt_and_tag(ADULTERATED_IN_TRANSIT_PAYLOAD, SHARED_KEY)
# Simula adulteração em trânsito: alteramos um byte do ciphertext+tag
adulterated_package = bytearray(encrypted_adulterated)
adulterated_package[len(adulterated_package) // 2] ^= 0xFF 
encrypted_adulterated_tampered = bytes(adulterated_package)

received_adulterated = decrypt_and_verify(nonce_adulterated, encrypted_adulterated_tampered, aad_test, SHARED_KEY, 3)

if received_adulterated is None:
    print("✅ SUCESSO: Payload adulterado foi REJEITADO (Integridade GCM verificada).")
else:
    print("❌ FALHA CRÍTICA: Payload adulterado foi aceito.")

# --- Teste 4: Replay Attack (Sequência 1 reenviada) ---
print("\n--- Teste 4: Ataque de Replay (Seq 1 reenviada) ---")
# Reenviamos o pacote válido da sequência 1
received_replay = decrypt_and_verify(nonce_valid, encrypted_valid, aad_test, SHARED_KEY, 1) 

if received_replay is None:
    print("✅ SUCESSO: Ataque de Replay foi REJEITADO (Sequência verificada).")
else:
    print("❌ FALHA CRÍTICA: Ataque de Replay foi aceito.")

# --- Verificação do Critério de Sucesso ---
# Total de eventos testados: 4 (V1, V2, Tampered, Replay)
# Aceitos: 2 (V1, V2)
# Rejeitados: 2 (Tampered, Replay)
# Taxa de rejeição de adulteração (Teste 3): 1/1 = 100%
# Taxa de aceitação de válidos (Teste 1+2): 2/2 = 100%
rejection_rate = 1.0 if received_adulterated is None else 0.0
acceptance_rate = 1.0 if received_valid is not None and received_valid_2 is not None else 0.0

print("\n--- Resumo de Critério de Sucesso ---")
print(f"Taxa de rejeição de adulteração: {rejection_rate * 100:.0f}% (Meta >= 99%)")
print(f"Taxa de aceitação de eventos válidos: {acceptance_rate * 100:.0f}% (Meta >= 100%)")