import os
import hmac
import hashlib
import time
import pytest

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

def load_asset(filename: str) -> tuple[str, bytes]:
    """Carrega o HMAC e os dados do asset."""
    with open(filename, 'rb') as f:
        # Lê o HMAC (que é uma string hex de 64 caracteres, codificada em UTF-8)
        hmac_bytes = f.read(HMAC_HEX_LENGTH)
        # Lê o restante como dados ofuscados
        loaded_data = f.read()
        # Decodifica o HMAC de volta para string hex
        hmac_tag = hmac_bytes.decode('utf-8')
        return hmac_tag, loaded_data

def verify_and_deobfuscate(hmac_tag: str, loaded_data: bytes, key: bytes) -> bytes | None:
    """Verifica a integridade e desofusca o asset."""
    # 1. Verificação de Integridade
    calculated_hmac = calculate_hmac(loaded_data, key)
    if calculated_hmac != hmac_tag:
        print("❌ FALHA DE INTEGRIDADE: O asset foi adulterado ou a chave está incorreta.")
        return None
    
    # 2. Desofuscação
    original_data = bytes([loaded_data[i] ^ key[i % len(key)] for i in range(len(loaded_data))])
    print("✅ Integridade OK. Asset desofuscado com sucesso.")
    return original_data

# --- Testes de Penetração (Execuções Independentes) ---

@pytest.fixture(scope="module")
def setup_asset():
    """Prepara o asset uma única vez para os testes."""
    obf_data = obfuscate(ASSET_ORIGINAL_DATA, SECRET_KEY)
    hmac_tag = calculate_hmac(obf_data, SECRET_KEY)
    save_asset(obf_data, hmac_tag, ASSET_FILENAME)
    yield
    # Limpeza após todos os testes
    if os.path.exists(ASSET_FILENAME):
        os.remove(ASSET_FILENAME)

def test_successful_recovery(setup_asset):
    """Testa o fluxo de sucesso (uso correto)."""
    hmac_tag, loaded_data = load_asset(ASSET_FILENAME)
    original_recovered = verify_and_deobfuscate(hmac_tag, loaded_data, SECRET_KEY)
    assert original_recovered == ASSET_ORIGINAL_DATA, "Falha na recuperação correta do asset."

def test_tampering_detection(setup_asset):
    """Testa a detecção de adulteração (ataque de modificação)."""
    hmac_tag, loaded_data = load_asset(ASSET_FILENAME)
    # Pequena alteração no dado extraído
    tampered_data = loaded_data[:-1] + b'\x00' 
    result_tampered = verify_and_deobfuscate(hmac_tag, tampered_data, SECRET_KEY)
    assert result_tampered is None, "A adulteração não foi detectada pelo HMAC."

def test_wrong_key_detection(setup_asset):
    """Testa a detecção de chave incorreta (ataque de chave)."""
    hmac_tag, loaded_data = load_asset(ASSET_FILENAME)
    WRONG_KEY = b"chave_errada"
    result_wrong_key = verify_and_deobfuscate(hmac_tag, loaded_data, WRONG_KEY)
    assert result_wrong_key is None, "A chave incorreta não foi detectada pelo HMAC."

def test_penetration_consistency(setup_asset):
    """Executa 3 execuções independentes para validar a consistência."""
    print("\n--- INICIANDO 3 EXECUÇÕES INDEPENDENTES DE PENETRAÇÃO ---")
    
    # Simula 3 execuções independentes (cada uma deve ser bem-sucedida no uso correto)
    for i in range(3):
        hmac_tag, loaded_data = load_asset(ASSET_FILENAME)
        original_recovered = verify_and_deobfuscate(hmac_tag, loaded_data, SECRET_KEY)
        assert original_recovered == ASSET_ORIGINAL_DATA, f"Execução {i+1} falhou na recuperação correta."
        print(f"Execução {i+1} concluída com sucesso.")
    
    print("--- 3 EXECUÇÕES INDEPENDENTES CONCLUÍDAS ---")


# --- Execução Principal para Demonstração Observável (Não-pytest) ---
def main_demonstration():
    """Demonstra o fluxo de sucesso e falha de integridade de forma observável."""
    print("--- INÍCIO DO TESTE DE SEGURANÇA DE ASSETS (DEMO) ---")
    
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
    if os.path.exists(ASSET_FILENAME):
        os.remove(ASSET_FILENAME)
    print("\n--- TESTE CONCLUÍDO ---")

if __name__ == "__main__":
    # Executa a demonstração observável primeiro
    main_demonstration()
    # Para garantir que o pytest seja executado corretamente pelo ambiente de teste
    # (Embora o ambiente de execução use 'pytest' diretamente, manter a estrutura completa)
    pass # O pytest será chamado externamente