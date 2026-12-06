import hashlib
import json
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import os

# --- Setup de Chaves (Simulação do Trust Anchor) ---
# Em um cenário real, a chave pública seria embutida no binário do cliente.
private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
public_key = private_key.public_key()

# Serialização da chave pública para simular o que o cliente carrega
public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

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
    # Serialização determinística é crucial para a assinatura funcionar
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
    # Deve usar a mesma serialização determinística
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

def run_update_check(manifest, signature, assets):
    """Executa a verificação completa do update: Autenticidade -> Integridade."""
    print("--- Iniciando Verificação de Update ---")
    
    # 1. Verificação de Autenticidade (Primeiro passo)
    if not verify_signature(manifest, signature, public_key):
        print("❌ Falha: Manifesto não autenticado (Assinatura inválida). Abortando.")
        return False
    print("✅ Autenticidade OK: Manifesto assinado corretamente.")

    # 2. Verificação de Integridade (Segundo passo)
    all_assets_ok = True
    for asset_name, expected_hash in assets.items():
        actual_hash = calculate_sha256(asset_name)
        
        # CORREÇÃO: Tratar explicitamente o caso em que o hash é None
        if actual_hash is None:
            print(f"❌ Falha: Asset {asset_name} não encontrado ou falha de leitura. Integridade comprometida.")
            all_assets_ok = False
            continue

        if actual_hash != expected_hash:
            # Apenas fatiar se for uma string válida (não None)
            print(f"❌ Falha: Hash de {asset_name} corrompido. Esperado: {expected_hash[:8]}..., Obtido: {actual_hash[:8]}...")
            all_assets_ok = False
        else:
            print(f"✅ Integridade OK: {asset_name} verificado.")
            
    if all_assets_ok:
        print("🎉 Sucesso: Update completo e íntegro. Instalando...")
        return True
    else:
        print("🛑 Falha na verificação de integridade. Update rejeitado. Mantendo versão anterior.")
        return False


# --- Cenários de Teste ---

# Setup de arquivos de teste
asset_a_content = b"This is the content of asset A."
asset_b_content = b"This is the content of asset B."
with open("asset_a.bin", "wb") as f: f.write(asset_a_content)
with open("asset_b.bin", "wb") as f: f.write(asset_b_content)

# Cálculos de Hash Esperados
hash_a = hashlib.sha256(asset_a_content).hexdigest()
hash_b = hashlib.sha256(asset_b_content).hexdigest()

# Manifesto Válido
manifest_valid = {
    "version": "1.1",
    "assets": {
        "asset_a.bin": hash_a,
        "asset_b.bin": hash_b
    }
}

# Assinatura Válida
signature_valid = sign_manifest(manifest_valid, private_key)

# Assinatura Inválida (Ataque de Autenticidade)
signature_invalid = b"totally_fake_signature"

# Teste 1: Update Válido (Deve passar)
print("\n=========================================")
print("TESTE 1: Update Válido")
run_update_check(manifest_valid, signature_valid, {"asset_a.bin": hash_a, "asset_b.bin": hash_b})

# Teste 2: Integridade Corrompida (Hash incorreto)
print("\n=========================================")
print("TESTE 2: Integridade Corrompida")
corrupted_manifest = manifest_valid.copy()
corrupted_manifest['assets']['asset_a.bin'] = "deadbeef" # Hash incorreto
run_update_check(corrupted_manifest, signature_valid, {"asset_a.bin": hash_a, "asset_b.bin": hash_b})

# Teste 3: Autenticidade Falha (Assinatura inválida)
print("\n=========================================")
print("TESTE 3: Autenticidade Falha")
run_update_check(manifest_valid, signature_invalid, {"asset_a.bin": hash_a, "asset_b.bin": hash_b})

# Teste 4: Falha de I/O (Asset ausente) - Teste da correção
print("\n=========================================")
print("TESTE 4: Falha de I/O (Asset ausente)")
assets_with_missing = {"asset_a.bin": hash_a, "asset_missing.bin": "00000000"}
run_update_check(manifest_valid, signature_valid, assets_with_missing)


# Limpeza
os.remove("asset_a.bin")
os.remove("asset_b.bin")