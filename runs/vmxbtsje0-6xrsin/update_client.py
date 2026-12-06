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

# --- Cenário de Teste: Atualização Válida ---
def setup_valid_update():
    """Cria arquivos e manifesto válidos para teste positivo."""
    # 1. Criar arquivos simulados
    with open("asset_a.bin", "w") as f: f.write("Content A")
    with open("asset_b.bin", "w") as f: f.write("Content B")

    # 2. Criar manifesto
    manifest = {
        "version": "1.1",
        "files": [
            {"name": "asset_a.bin", "sha256": calculate_sha256("asset_a.bin")},
            {"name": "asset_b.bin", "sha256": calculate_sha256("asset_b.bin")}
        ]
    }
    
    # 3. Assinar
    signature = sign_manifest(manifest, private_key)
    
    return manifest, signature

# --- Cenário de Teste: Arquivo Corrompido ---
def setup_corrupted_update():
    """Modifica um arquivo após a criação do manifesto."""
    # 1. Criar arquivos válidos inicialmente
    with open("asset_a.bin", "w") as f: f.write("Content A")
    with open("asset_b.bin", "w") as f: f.write("Content B")

    # 2. Criar manifesto (baseado nos hashes corretos)
    manifest = {
        "version": "1.1",
        "files": [
            {"name": "asset_a.bin", "sha256": calculate_sha256("asset_a.bin")},
            {"name": "asset_b.bin", "sha256": calculate_sha256("asset_b.bin")}
        ]
    }
    
    # 3. Assinar
    signature = sign_manifest(manifest, private_key)
    
    # 4. Corromper o arquivo (alterar o conteúdo)
    with open("asset_b.bin", "w") as f: f.write("Content B_TAMPERED")
    
    return manifest, signature

# --- Execução Principal ---
print("--- Teste 1: Atualização Válida (Sucesso Esperado) ---")
manifest_valid, signature_valid = setup_valid_update()
is_signed_valid = verify_signature(manifest_valid, signature_valid, public_key)
print(f"1. Assinatura Válida? {is_signed_valid}")

if is_signed_valid:
    all_hashes_match = True
    for file_info in manifest_valid['files']:
        calculated_hash = calculate_sha256(file_info['name'])
        if calculated_hash != file_info['sha256']:
            all_hashes_match = False
            break
    print(f"2. Todos os Hashes Correspondem? {all_hashes_match}")
    if all_hashes_match:
        print("✅ Critério de Sucesso Atendido: Update aceito.")
    else:
        print("❌ Falha: Hashes não correspondem em update válido.")
else:
    print("❌ Falha: Assinatura inválida em update válido.")


print("\n--- Teste 2: Arquivo Corrompido (Rejeição Esperada) ---")
manifest_corrupt, signature_corrupt = setup_corrupted_update()
is_signed_corrupt = verify_signature(manifest_corrupt, signature_corrupt, public_key)
print(f"1. Assinatura Válida? {is_signed_corrupt}")

if is_signed_corrupt:
    all_hashes_match = True
    for file_info in manifest_corrupt['files']:
        calculated_hash = calculate_sha256(file_info['name'])
        if calculated_hash != file_info['sha256']:
            all_hashes_match = False
            break
    print(f"2. Todos os Hashes Correspondem? {all_hashes_match}")
    if not all_hashes_match:
        print("✅ Critério de Sucesso Atendido: Update rejeitado devido à integridade falha.")
    else:
        print("❌ Falha: Update corrompido aceito.")
else:
    print("✅ Critério de Sucesso Atendido: Update rejeitado devido à autenticidade falha.")

# Limpeza
os.remove("asset_a.bin")
os.remove("asset_b.bin")