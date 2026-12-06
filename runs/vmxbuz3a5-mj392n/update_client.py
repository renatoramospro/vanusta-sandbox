import hashlib
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import os

# --- Setup de Chaves (Simulação do Trust Anchor e Revogação) ---
# 1. Chave Raiz Confiável (Trust Anchor) - Embutida no cliente
TRUST_ANCHOR_PUBLIC_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048).public_key()
TRUST_ANCHOR_PEM = TRUST_ANCHOR_PUBLIC_KEY.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

# 2. Chave de Teste (Usada para assinar updates)
test_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
test_public_key = test_private_key.public_key()
TEST_PUBLIC_PEM = test_public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

# 3. Lista de Chaves Revogadas (Simulação de CRL/OCSP)
# Em um cenário real, esta lista seria atualizada de forma segura.
REVOKED_KEYS_PEM = {
    # Simulando que a chave de teste foi revogada
    TEST_PUBLIC_PEM.decode('utf-8'): True
}

# --- Funções de Utilidade ---
def calculate_sha256(file_path):
    """Calcula o hash SHA-256 de um arquivo. Retorna None se o arquivo não for encontrado."""
    hasher = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()
    except FileNotFoundError:
        return None

def sign_manifest(manifest_data, private_key):
    """Assina o manifesto serializado."""
    manifest_bytes = json.dumps(manifest_data, sort_keys=True).encode('utf-8')
    signature = private_key.sign(
        manifest_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return signature

def verify_signature(manifest_data, signature, public_key):
    """Verifica a assinatura do manifesto."""
    manifest_bytes = json.dumps(manifest_data, sort_keys=True).encode('utf-8')
    try:
        public_key.verify(
            signature,
            manifest_bytes,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except InvalidSignature:
        return False

def is_key_revoked(public_key_pem):
    """Verifica se a chave pública está na lista de revogadas."""
    pem_str = public_key_pem.decode('utf-8')
    return pem_str in REVOKED_KEYS_PEM

def run_update_check(manifest, signature, public_key_pem):
    """Executa a verificação de segurança em ordem: Revogação -> Autenticidade -> Integridade."""
    print("--- Iniciando Verificação de Update ---")

    # 1. Verificação de Revogação (Novo critério de segurança)
    if is_key_revoked(public_key_pem):
        print("❌ Falha: Manifesto não autenticado (Chave revogada). Abortando.")
        return False

    # 2. Verificação de Autenticidade (Assinatura)
    if not verify_signature(manifest, signature, public_key_pem):
        print("❌ Falha: Manifesto não autenticado (Assinatura inválida). Abortando.")
        return False

    # 3. Verificação de Integridade (Hashes dos Assets)
    all_assets_ok = True
    for asset_name, expected_hash in manifest['assets'].items():
        actual_hash = calculate_sha256(asset_name)
        
        # Tratamento seguro do None (Correção anterior)
        if actual_hash is None:
            print(f"❌ Falha: Asset {asset_name} não encontrado ou erro de I/O. Abortando.")
            all_assets_ok = False
            break
        
        if actual_hash != expected_hash:
            print(f"❌ Falha: Hash de {asset_name} corrompido. Esperado: {expected_hash[:8]}..., Obtido: {actual_hash[:8]}...")
            all_assets_ok = False
            break
    
    if all_assets_ok:
        print("✅ Autenticidade OK: Manifesto assinado corretamente.")
        print("✅ Integridade OK: Todos os assets verificados.")
        print("🎉 Sucesso: Update completo e íntegro. Instalando...")
        return True
    else:
        return False


# --- Setup de Testes ---
# Criação de arquivos de teste
os.makedirs("assets", exist_ok=True)
with open("assets/asset_a.bin", "wb") as f: f.write(b"data_a")
with open("assets/asset_b.bin", "wb") as f: f.write(b"data_b")

# Manifesto Válido
valid_manifest = {
    "version": "1.0.1",
    "assets": {
        "assets/asset_a.bin": "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e", # SHA256("data_a")
        "assets/asset_b.bin": "3f0207573514301330e9702227a0219726823230669321e23501860933263561"  # SHA256("data_b")
    }
}

# Assinatura Válida (usando a chave de teste)
valid_signature = sign_manifest(valid_manifest, test_private_key)

# --- Execução dos Cenários ---

# TESTE 1: Update Válido (Chave não revogada)
print("\n=========================================")
print("TESTE 1: Update Válido")
run_update_check(valid_manifest, valid_signature, TEST_PUBLIC_PEM)

# TESTE 2: Integridade Corrompida (Manifesto assinado, mas asset alterado)
corrupted_manifest = valid_manifest.copy()
corrupted_manifest['assets']['assets/asset_a.bin'] = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
print("\n=========================================")
print("TESTE 2: Integridade Corrompida")
run_update_check(corrupted_manifest, valid_signature, TEST_PUBLIC_PEM)

# TESTE 3: Autenticidade Falha (Assinatura inválida)
invalid_signature = b"totally_fake_signature"
print("\n=========================================")
print("TESTE 3: Autenticidade Falha")
run_update_check(valid_manifest, invalid_signature, TEST_PUBLIC_PEM)

# TESTE 4: Falha de I/O (Asset ausente)
missing_asset_manifest = valid_manifest.copy()
del missing_asset_manifest['assets']['assets/asset_a.bin']
missing_asset_manifest['assets']['assets/asset_c_missing.bin'] = "0000000000000000000000000000000000000000000000000000000000000000"
print("\n=========================================")
print("TESTE 4: Falha de I/O (Asset ausente)")
run_update_check(missing_asset_manifest, valid_signature, TEST_PUBLIC_PEM)

# TESTE 5: Chave Revogada (Corrigindo a reprovação da Security)
print("\n=========================================")
print("TESTE 5: Chave Revogada")
run_update_check(valid_manifest, valid_signature, TEST_PUBLIC_PEM.encode('utf-8')) # Passa o PEM como bytes para comparação