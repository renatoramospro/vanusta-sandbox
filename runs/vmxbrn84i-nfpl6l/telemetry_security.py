import os
import json
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes

# CORREÇÃO 1: Chave AES-256 (32 bytes)
SHARED_KEY = os.urandom(32) 
NONCE_SIZE = 12 # Tamanho recomendado para AES-GCM

def encrypt_and_tag(data_dict: dict, key: bytes) -> tuple[bytes, bytes, bytes]:
    """Criptografa os dados, gerando nonce, ciphertext e tag."""
    # Serializa o dicionário, incluindo metadados de segurança (seq/timestamp)
    data_bytes = json.dumps(data_dict).encode('utf-8')
    
    nonce = os.urandom(NONCE_SIZE)
    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=default_backend())
    encryptor = cipher.encryptor()
    
    # CORREÇÃO 2: Uso de AAD para autenticar metadados de protocolo (ex: ID do jogo)
    # Aqui, usamos um ID de jogo fixo como AAD para garantir que o pacote pertence a este contexto.
    aad = b"game_telemetry_v1" 
    encryptor.authenticate_additional_data(aad)
    
    ciphertext = encryptor.update(data_bytes) + encryptor.finalize()
    tag = encryptor.tag
    
    # Retorna nonce, ciphertext + tag, e AAD (para verificação)
    return nonce, ciphertext + tag, aad

def decrypt_and_verify(nonce: bytes, ciphertext_with_tag: bytes, aad: bytes, key: bytes) -> dict | None:
    """Descriptografa e verifica a integridade. Retorna dict ou None se falhar."""
    # Separa o ciphertext do tag (últimos 16 bytes para AES-GCM)
    tag = ciphertext_with_tag[-16:]
    ciphertext = ciphertext_with_tag[:-16]
    
    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce, tag, aad), backend=default_backend())
    decryptor = cipher.decryptor()
    
    try:
        decrypted_data = decryptor.update(ciphertext) + decryptor.finalize()
        return json.loads(decrypted_data.decode('utf-8'))
    except Exception:
        # Falha na verificação do tag (integridade comprometida) ou AAD incorreto
        return None

# --- Teste de Fluxo ---

# 1. Payload Válido (incluindo sequência para prevenir replay)
VALID_PAYLOAD = {
    "event": "match_end", 
    "score": 100, 
    "latency_ms": 45, 
    "sequence": 12345 # Prevenção básica de Replay
}

# 2. Payload Adulterado (alteração no corpo)
ADULTERATED_PAYLOAD = {
    "event": "match_end", 
    "score": 9999, # Alterado
    "latency_ms": 45, 
    "sequence": 12345
}

# --- Teste 1: Envio Válido ---
nonce_valid, encrypted_valid, aad_test = encrypt_and_tag(VALID_PAYLOAD, SHARED_KEY)
print("--- Teste 1: Envio Válido ---")
received_valid = decrypt_and_verify(nonce_valid, encrypted_valid, aad_test, SHARED_KEY)

# --- Teste 2: Recepção Válida ---
if received_valid is not None and received_valid.get("score") == 100:
    print("✅ SUCESSO: Payload Válido foi aceito e verificado corretamente.")
else:
    print("❌ FALHA CRÍTICA: Payload Válido foi rejeitado.")

# --- Teste 3: Envio Adulterado ---
nonce_adulterated, encrypted_adulterated, aad_test = encrypt_and_tag(ADULTERATED_PAYLOAD, SHARED_KEY)
# Simula adulteração em trânsito: alteramos um byte do ciphertext
# Nota: O GCM detectará a alteração do conteúdo, não apenas a alteração do payload original.
# Para simular adulteração *em trânsito* (e não apenas enviar um payload diferente), alteramos o pacote criptografado.
adulterated_package = bytearray(encrypted_adulterated)
# Alterar um byte no meio do pacote criptografado (que inclui o tag)
adulterated_package[len(adulterated_package) // 2] ^= 0xFF 
encrypted_adulterated_tampered = bytes(adulterated_package)

print("\n--- Teste 3: Payload Adulterado em Trânsito ---")
received_adulterated = decrypt_and_verify(nonce_adulterated, encrypted_adulterated_tampered, aad_test, SHARED_KEY)

# --- Teste 4: Verificação do Critério de Sucesso (Rejeição) ---
if received_adulterated is None:
    print("✅ SUCESSO: Payload adulterado foi REJEITADO (Integridade verificada).")
else:
    print("❌ FALHA CRÍTICA: Payload adulterado foi aceito.")

# Verificação da taxa de rejeição (1 caso de teste = 100% de rejeição neste teste)
rejection_rate = 1.0 if received_adulterated is None else 0.0
print(f"\nTaxa de rejeição de adulteração no teste: {rejection_rate * 100:.0f}% (Meta >= 99%)")