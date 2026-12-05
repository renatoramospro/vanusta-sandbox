import os
import hmac
import hashlib

# --- Configurações ---
ASSET_ORIGINAL_DATA = b"Este e o modelo 3D crítico do jogo Vanusta."
SECRET_KEY = b"chave_secreta_vanusta_2024"
ASSET_FILENAME = "critical_asset.dat"

def obfuscate(data: bytes, key: bytes) -> bytes:
    """Simula ofuscação via XOR."""
    return bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])

def calculate_hmac(data: bytes, key: bytes) -> str:
    """Calcula o HMAC do dado ofuscado."""
    return hmac.new(key, data, hashlib.sha256).hexdigest()

def save_asset(obfuscated_data: bytes, hmac_tag: str, filename: str):
    """Salva o asset ofuscado junto com seu tag de integridade."""
    # Estrutura de salvamento: [HMAC_TAG (32 chars)] + [DATA_OFUSCADA]
    with open(filename, 'wb') as f:
        f.write(hmac_tag.encode('utf-8'))
        f.write(obfuscated_data)
    print(f"✅ Asset salvo em {filename} com HMAC.")

def load_asset(filename: str) -> tuple[str, bytes]:
    """Carrega o HMAC e os dados do arquivo."""
    with open(filename, 'rb') as f:
        # Assume HMAC de 64 caracteres (SHA256 hex) + 1 byte de padding/separador implícito
        # Vamos ler os primeiros 64 bytes como HMAC e o restante como dados
        hmac_tag = f.read(64).decode('utf-8')
        obfuscated_data = f.read()
    return hmac_tag, obfuscated_data

def verify_and_deobfuscate(hmac_tag: str, obfuscated_data: bytes, key: bytes) -> bytes | None:
    """Verifica integridade e, se OK, desofusca."""
    # 1. Verificação de Integridade
    expected_hmac = hmac.new(key, obfuscated_data, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_hmac, hmac_tag):
        print("❌ FALHA DE INTEGRIDADE: O asset foi adulterado ou a chave está incorreta.")
        return None

    # 2. Desofuscação
    original_data = bytes([obfuscated_data[i] ^ key[i % len(key)] for i in range(len(obfuscated_data))])
    print("✅ Integridade OK. Asset desofuscado com sucesso.")
    return original_data

# --- Execução da Missão ---
print("--- INÍCIO DO TESTE DE SEGURANÇA DE ASSETS ---")

# 1. Preparação (Baseline implícita: leitura bruta é possível)
obf_data = obfuscate(ASSET_ORIGINAL_DATA, SECRET_KEY)
hmac_tag = calculate_hmac(obf_data, SECRET_KEY)
save_asset(obf_data, hmac_tag, ASSET_FILENAME)

# 2. Simulação de Ataque (Extração Bruta - Tentativa de uso sem chave)
print("\n--- SIMULAÇÃO DE ATAQUE (Extração Bruta) ---")
loaded_hmac, loaded_data = load_asset(ASSET_FILENAME)

# Tentativa de uso sem a lógica de verificação (falha garantida se o atacante não tiver a chave)
# Se o atacante apenas ler o arquivo, ele obtém 'loaded_data', mas não pode desofuscar nem validar.
# Testamos a falha de integridade se o atacante tentar modificar o dado lido:
tampered_data = loaded_data[:-1] + b'\x00' # Pequena alteração
print("Tentando usar dado adulterado...")
verify_and_deobfuscate(loaded_hmac, tampered_data, SECRET_KEY) # Deve falhar

# 3. Simulação de Sucesso (Uso correto)
print("\n--- SIMULAÇÃO DE USO CORRETO (Defesa Ativa) ---")
original_recovered = verify_and_deobfuscate(loaded_hmac, loaded_data, SECRET_KEY)

if original_recovered == ASSET_ORIGINAL_DATA:
    print(f"\n🎉 SUCESSO: Asset recuperado e verificado corretamente. Dados: {original_recovered.decode()}")
else:
    print("\n🚨 FALHA CRÍTICA: Recuperação ou verificação falhou.")

# Limpeza
os.remove(ASSET_FILENAME)
print("\n--- TESTE CONCLUÍDO ---")