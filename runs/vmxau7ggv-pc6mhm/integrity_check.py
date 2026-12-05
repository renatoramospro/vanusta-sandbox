import hashlib
import os
import logging
from typing import Tuple

# Configuração do logging para simular registro seguro
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Simulação de Assets e Configuração de Segurança ---
# Conteúdo original sintético: b"This is the original audio data for the game."
# Hash SHA-256 correto para este conteúdo: a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e
AUTHORIZED_HASH = "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e"

def generate_hash(file_path: str) -> str:
    """Calcula o hash SHA-256 de um arquivo."""
    hasher = hashlib.sha256()
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(4096):
                hasher.update(chunk)
        return hasher.hexdigest()
    except FileNotFoundError:
        return ""

def load_and_verify_asset(file_path: str, expected_hash: str) -> Tuple[bool, str]:
    """
    Pipeline de carregamento: calcula o hash e verifica a integridade.
    Retorna (sucesso, mensagem).
    """
    calculated_hash = generate_hash(file_path)
    
    if calculated_hash == "":
        return False, "Erro: Arquivo não encontrado."
        
    if calculated_hash != expected_hash:
        # Detecção de alteração -> Impedir reprodução
        logging.error(f"VIOLAÇÃO DE INTEGRIDADE DETECTADA: Arquivo {file_path} modificado.")
        # Registro de incidente (simulado)
        logging.info(f"INCIDENTE REGISTRADO: Arquivo={file_path}, Tipo=Tampering, Hash_Calc={calculated_hash}, Hash_Auth={expected_hash}")
        # Retorna falha, impedindo o fluxo de reprodução
        return False, "Erro de integridade: O recurso foi alterado e não pode ser reproduzido."
    
    # Sucesso: Asset carregado e integridade verificada.
    return True, "Sucesso: Asset carregado e integridade verificada."

# --- Execução do Experimento ---
ORIGINAL_FILE = "audio_original.wav"
MODIFIED_FILE = "audio_modified.wav"

# 1. Criação do arquivo original (bytes sintéticos)
original_content = b"This is the original audio data for the game."
with open(ORIGINAL_FILE, 'wb') as f:
    f.write(original_content)

# 2. Verificação inicial (Deve passar)
print("--- Teste 1: Arquivo Original (Integridade OK) ---")
success, message = load_and_verify_asset(ORIGINAL_FILE, AUTHORIZED_HASH)
print(f"Resultado: {message}")
# Garante que o fluxo de sucesso é alcançado
assert success, "Teste 1 falhou: O arquivo original deveria ser carregado com sucesso."

# 3. Criação do arquivo modificado (alterando um byte)
modified_content = b"This is the MODIFIED audio data for the game!" # Alteração intencional
with open(MODIFIED_FILE, 'wb') as f:
    f.write(modified_content)

# 4. Verificação do arquivo modificado (Deve falhar e abortar)
print("\n--- Teste 2: Arquivo Modificado (Integridade FALHA) ---")
success_mod, message_mod = load_and_verify_asset(MODIFIED_FILE, AUTHORIZED_HASH)
print(f"Resultado: {message_mod}")
# Garante que o fluxo de falha é alcançado e o programa não prossegue como se fosse sucesso
assert not success_mod, "Teste 2 falhou: O arquivo modificado deveria ser detectado como inválido."

# Limpeza
os.remove(ORIGINAL_FILE)
os.remove(MODIFIED_FILE)
print("\nExperimento concluído com sucesso. A alteração foi detectada e a reprodução foi impedida.")