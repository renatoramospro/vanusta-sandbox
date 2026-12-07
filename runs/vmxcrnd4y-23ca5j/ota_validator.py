import hashlib
import json

# Simulação de dados
FIRMWARE_V1_HASH = hashlib.sha256(b"firmware_v1_data").hexdigest()
FIRMWARE_V2_HASH = hashlib.sha256(b"firmware_v2_data").hexdigest()
FIRMWARE_V3_HASH = hashlib.sha256(b"firmware_v3_data").hexdigest()

# Simulação de assinaturas (em um cenário real, seriam assinaturas ECDSA)
SIGNATURE_V2 = "sig_v2_valid"
SIGNATURE_V3 = "sig_v3_valid"

# Estado atual do dispositivo
CURRENT_VERSION = 2

def verify_signature(firmware_hash: str, signature: str, expected_version: int) -> bool:
    """
    Simula a verificação criptográfica (ECDSA/SHA-256).
    CORREÇÃO: Agora verifica se o hash fornecido corresponde ao hash esperado para a versão,
    e só então valida a assinatura simulada.
    """
    expected_hash = None
    if expected_version == 2:
        expected_hash = FIRMWARE_V2_HASH
    elif expected_version == 3:
        expected_hash = FIRMWARE_V3_HASH

    # 1. Validação de Integridade (Hash)
    if firmware_hash != expected_hash:
        print(f"DEBUG: Hash mismatch for V{expected_version}. Expected {expected_hash[:8]}..., Got {firmware_hash[:8]}...")
        return False

    # 2. Validação de Autenticidade (Assinatura)
    if expected_version == 2 and signature == SIGNATURE_V2:
        return True
    if expected_version == 3 and signature == SIGNATURE_V3:
        return True
    return False

def validate_ota(firmware_data: dict, current_version: int) -> tuple[bool, str]:
    """Fluxo de validação completo: Criptografia + Rollback Seguro."""
    new_version = firmware_data['version']
    new_hash = firmware_data['hash']
    signature = firmware_data['signature']

    # 1. Rollback Seguro (Prevenção de Downgrade)
    if new_version <= current_version:
        return False, f"Erro de Rollback: Versão {new_version} não é maior que a atual {current_version}."

    # 2. Validação Criptográfica (Agora inclui hash)
    if not verify_signature(new_hash, signature, new_version):
        return False, "Erro de Validação: Assinatura ou Hash inválido."

    # 3. Sucesso
    return True, f"Sucesso: Firmware V{new_version} validado e pronto para instalação."

# --- Testes ---

# Teste 1: Sucesso (V2 -> V3)
update_v3 = {'version': 3, 'hash': FIRMWARE_V3_HASH, 'signature': SIGNATURE_V3}
success, message = validate_ota(update_v3, CURRENT_VERSION)
print(f"Teste 1 (V2->V3): Sucesso={success}, Mensagem='{message}'")

# Teste 2: Falha de Downgrade (V3 -> V2) - Ataque ao Rollback Seguro
update_v2 = {'version': 2, 'hash': FIRMWARE_V2_HASH, 'signature': SIGNATURE_V2}
success, message = validate_ota(update_v2, CURRENT_VERSION)
print(f"Teste 2 (V3->V2 Downgrade): Sucesso={success}, Mensagem='{message}'")

# Teste 3: Falha de Verificação Criptográfica (Hash incorreto - Tampering)
update_tampered = {'version': 3, 'hash': "hash_tampered", 'signature': SIGNATURE_V3}
success, message = validate_ota(update_tampered, CURRENT_VERSION)
print(f"Teste 3 (Tampering): Sucesso={success}, Mensagem='{message}'")