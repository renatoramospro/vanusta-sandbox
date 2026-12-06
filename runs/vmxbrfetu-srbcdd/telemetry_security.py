import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Chave secreta compartilhada (em produção, viria de um KMS/ECDHE)
SHARED_KEY = b'a_very_secret_key_for_telemetry_12345'
NONCE_SIZE = 12 # Tamanho recomendado para AES-GCM

def encrypt_and_tag(data: bytes, key: bytes) -> tuple[bytes, bytes]:
    """Criptografa os dados e retorna (nonce, ciphertext_with_tag)."""
    nonce = os.urandom(NONCE_SIZE)
    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(data) + encryptor.finalize()
    # O tag de autenticação é retornado pelo GCM após finalize()
    tag = encryptor.tag
    return nonce, ciphertext + tag

def decrypt_and_verify(nonce: bytes, ciphertext_with_tag: bytes, key: bytes) -> bytes | None:
    """Descriptografa e verifica a integridade. Retorna None se falhar."""
    # Separa o ciphertext do tag (últimos 16 bytes para AES-GCM)
    tag = ciphertext_with_tag[-16:]
    ciphertext = ciphertext_with_tag[:-16]
    
    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce, tag), backend=default_backend())
    decryptor = cipher.decryptor()
    
    try:
        decrypted_data = decryptor.update(ciphertext) + decryptor.finalize()
        return decrypted_data
    except Exception:
        # Falha na verificação do tag (integridade comprometida)
        return None

# --- Teste de Fluxo ---
TELEMETRY_PAYLOAD = b'{"event": "match_end", "score": 100, "latency_ms": 45}'

# 1. Envio (Criptografia)
nonce, encrypted_package = encrypt_and_tag(TELEMETRY_PAYLOAD, SHARED_KEY)
print(f"--- Envio Válido ---")
print(f"Payload original: {TELEMETRY_PAYLOAD.decode()}")
print(f"Nonce gerado: {nonce.hex()}")
print(f"Pacote criptografado (incluindo tag): {encrypted_package.hex()[:64]}...")

# 2. Recepção (Verificação) - Sucesso
received_data_valid = decrypt_and_verify(nonce, encrypted_package, SHARED_KEY)
print("\n--- Teste de Recepção Válida ---")
if received_data_valid == TELEMETRY_PAYLOAD:
    print("✅ SUCESSO: Payload validado e íntegro.")
else:
    print("❌ FALHA: Payload válido não foi recuperado corretamente.")

# 3. Ataque (Adulteração) - Falha esperada
# Adulteramos um byte no meio do pacote criptografado
adulterated_package = bytearray(encrypted_package)
# Alterar um byte arbitrário (garante que o tag falhará)
adulterated_package[20] = (adulterated_package[20] + 1) % 256 
adulterated_package = bytes(adulterated_package)

print("\n--- Teste de Recepção Adulterada (Ataque MITM) ---")
received_data_adulterated = decrypt_and_verify(nonce, adulterated_package, SHARED_KEY)

# 4. Verificação do Critério de Sucesso (Rejeição)
if received_data_adulterated is None:
    print("✅ SUCESSO: Payload adulterado foi REJEITADO (Integridade verificada).")
else:
    print("❌ FALHA CRÍTICA: Payload adulterado foi aceito.")

# Verificação da taxa de rejeição (1 caso de teste = 100% de rejeição neste teste)
rejection_rate = 1.0 if received_data_adulterated is None else 0.0
print(f"\nTaxa de rejeição de adulteração no teste: {rejection_rate * 100:.0f}% (Meta >= 99%)")