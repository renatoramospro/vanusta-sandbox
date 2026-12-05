import os
import hmac
import hashlib

# --- Configurações ---
# CORREÇÃO: Usar string Unicode e codificar explicitamente para bytes, ou usar apenas ASCII.
# Usando ASCII para garantir compatibilidade com b"" literal.
ASSET_ORIGINAL_DATA = b"Este e o modelo 3D critico do jogo Vanusta."
SECRET_KEY = b"chave_secreta_vanusta_2024"
ASSET_FILENAME = "critical_asset.dat"
HMAC_HEX_LENGTH = 64 # SHA256 em hexadecimal

def obfuscate(data: bytes, key: bytes) -> bytes:
    """Simula ofuscação via XOR."""
    return bytes([data[i] ^ key[i % len(key)] for i in range(len(data))])

def calculate_hmac(data: bytes, key: bytes) -> str:
    """Calcula o HMAC do dado ofuscado e retorna o HEX digest."""
    return hmac.new(key, data, hashlib.sha256).hexdigest()

def save_asset(obfuscated_data: bytes, hmac_tag: str, filename: str):
    """Salva o asset ofuscado junto com seu tag de integridade."""
    # Estrutura de salvamento: [HMAC_TAG (64 bytes)] + [DATA_OFUSCADA]
    # O HMAC_TAG (string hex) deve ser codificado para bytes antes de salvar.
    hmac_bytes = hmac_tag.encode('utf-8')
    with open(filename, 'wb') as f:
        f.write(hmac_bytes)
        f.write(obfuscated_data)
    print(f"✅ Asset salvo em {filename} com HMAC de {len(hmac_bytes)} bytes.")

def load_asset(filename: str) -> tuple[str, bytes]:
    """Carrega o HMAC e os dados do arquivo."""
    with open(filename, 'rb') as f:
        # CORREÇÃO: Ler exatamente o tamanho do HMAC (64 caracteres hex -> 64 bytes)
        hmac_bytes = f.read(HMAC_HEX_LENGTH)
        if len(hmac_bytes) != HMAC_HEX_LENGTH:
            raise IOError("Arquivo corrompido: Tamanho do HMAC incorreto.")
        
        hmac_tag = hmac_bytes.decode('utf-8')
        
        # Ler o restante do arquivo como dados ofuscados
        loaded_data = f.read()
        
    print("✅ Leitura do arquivo concluída.")
    return hmac_tag, loaded_data

def verify_and_deobfuscate(loaded_hmac: str, loaded_data: bytes, key: bytes) -> bytes | None:
    """Verifica a integridade e desofusca o asset."""
    # 1. Verificação de Integridade
    calculated_hmac = calculate_hmac(loaded_data, key)
    if not hmac.compare_digest(loaded_hmac, calculated_hmac):
        print("❌ FALHA DE INTEGRIDADE: O asset foi adulterado ou a chave está incorreta.")
        return None
    
    # 2. Desofuscação
    original_data = bytes([loaded_data[i] ^ key[i % len(key)] for i in range(len(loaded_data))])
    print("✅ Integridade OK. Asset desofuscado com sucesso.")
    return original_data

# --- Execução da Missão ---
print("--- INÍCIO DO TESTE DE SEGURANÇA DE ASSETS ---")

# 1. Preparação
obf_data = obfuscate(ASSET_ORIGINAL_DATA, SECRET_KEY)
hmac_tag = calculate_hmac(obf_data, SECRET_KEY)
save_asset(obf_data, hmac_tag, ASSET_FILENAME)

# 2. Simulação de Ataque (Extração Bruta - Tentativa de uso sem chave/integridade)
print("\n--- SIMULAÇÃO DE ATAQUE (Extração Bruta) ---")
loaded_hmac, loaded_data = load_asset(ASSET_FILENAME)

# Tentativa de uso com dado adulterado (simulando modificação após extração)
tampered_data = loaded_data[:-1] + b'\x00' # Pequena alteração
print("Tentando usar dado adulterado...")
result_tampered = verify_and_deobfuscate(loaded_hmac, tampered_data, SECRET_KEY)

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