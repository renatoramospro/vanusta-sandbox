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
    """Calcula o hash SHA-256 de um arquivo."""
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

def run_update_check(manifest, signature, asset_files):
    """Simula o fluxo de verificação do cliente."""
    print("--- Iniciando Verificação de Update ---")
    
    # 1. Autenticidade: Verificar assinatura do manifesto primeiro
    if not verify_signature(manifest, signature, public_key):
        print("❌ Falha: Assinatura do manifesto inválida. Update rejeitado devido à autenticidade falha.")
        return False

    print("✅ Autenticidade OK: Manifesto assinado corretamente.")

    # 2. Integridade: Verificar hashes dos assets
    all_assets_ok = True
    for asset_name, expected_hash in manifest['assets'].items():
        actual_hash = calculate_sha256(asset_files[asset_name])
        if actual_hash != expected_hash:
            print(f"❌ Falha: Hash de {asset_name} corrompido. Esperado: {expected_hash[:8]}..., Obtido: {actual_hash[:8]}...")
            all_assets_ok = False
        else:
            print(f"✅ Integridade OK: {asset_name} corresponde ao hash esperado.")
    
    # 3. Imutabilidade/Rejeição: Aceitar somente se ambos forem OK
    if all_assets_ok:
        print("✅ Critério de Sucesso Atendido: Update válido e aceito.")
        return True
    else:
        print("❌ Falha: Update corrompido aceito. Rejeitado devido à integridade falha.")
        return False

# --- Geração de Dados (Emissor) ---
# Criar arquivos de teste
with open("asset_a.bin", "wb") as f:
    f.write(b"Content of Asset A")
with open("asset_b.bin", "wb") as f:
    f.write(b"Content of Asset B")

# Calcular hashes reais
hash_a = calculate_sha256("asset_a.bin")
hash_b = calculate_sha256("asset_b.bin")

# Criar manifesto
manifest_valid = {
    "version": "1.1",
    "assets": {
        "asset_a.bin": hash_a,
        "asset_b.bin": hash_b
    }
}

# Assinar manifesto
signature_valid = sign_manifest(manifest_valid, private_key)

# --- Cenários de Teste ---

# Teste 1: Válido (Deve passar)
print("\n=========================================")
print("TESTE 1: Update Válido")
run_update_check(manifest_valid, signature_valid, {"asset_a.bin": hash_a, "asset_b.bin": hash_b})

# Teste 2: Integridade Falha (Arquivo corrompido)
print("\n=========================================")
print("TESTE 2: Integridade Falha (Arquivo A alterado)")
# Corrompe o arquivo A
with open("asset_a.bin", "wb") as f:
    f.write(b"Content of Asset A MODIFIED")
# O manifesto original ainda aponta para o hash antigo
run_update_check(manifest_valid, signature_valid, {"asset_a.bin": hash_a, "asset_b.bin": hash_b}) # Nota: O hash_a usado aqui é o antigo, o cálculo real será diferente

# Teste 3: Autenticidade Falha (Manifesto forjado/assinatura inválida)
print("\n=========================================")
print("TESTE 3: Autenticidade Falha (Assinatura inválida)")
signature_invalid = b"totally_fake_signature"
run_update_check(manifest_valid, signature_invalid, {"asset_a.bin": hash_a, "asset_b.bin": hash_b})


# Limpeza
os.remove("asset_a.bin")
os.remove("asset_b.bin")