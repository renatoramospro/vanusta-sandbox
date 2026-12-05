import hashlib
import os
import logging
from typing import Tuple

# Configuração do logging para simular registro seguro
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Simulação de Assets e Configuração de Segurança ---
# Conteúdo original sintético: b"This is the original audio data for the game."
ORIGINAL_CONTENT_BYTES = b"This is the original audio data for the game."

def generate_hash(data: bytes) -> str:
    """Calcula o hash SHA-256 de dados brutos."""
    return hashlib.sha256(data).hexdigest()

# 1. Geração dinâmica do hash autorizado (Correção principal)
AUTHORIZED_HASH = generate_hash(ORIGINAL_CONTENT_BYTES)
logging.info(f"Hash Autorizado Gerado Dinamicamente: {AUTHORIZED_HASH}")

# SIMULAÇÃO DE ASSINATURA DIGITAL: Assumimos que a assinatura é válida se o hash for o autorizado.
def verify_signature(calculated_hash: str) -> bool:
    """Simula a verificação de assinatura digital (RSA/ECDSA)."""
    return calculated_hash == AUTHORIZED_HASH

def load_and_verify_asset(file_path: str, expected_hash: str) -> Tuple[bool, str]:
    """Carrega o asset, calcula o hash e verifica a integridade/assinatura."""
    try:
        with open(file_path, "rb") as f:
            content = f.read()
        
        calculated_hash = generate_hash(content)
        
        if not verify_signature(calculated_hash):
            logging.error(f"VIOLAÇÃO DE INTEGRIDADE DETECTADA: Arquivo {file_path} modificado.")
            logging.info(f"INCIDENTE REGISTRADO: Arquivo={file_path}, Tipo=Tampering, Hash_Calc={calculated_hash}")
            return False, "Erro de integridade: O recurso foi alterado e não pode ser reproduzido."
        
        # Se a verificação passar, o conteúdo pode ser carregado
        return True, "Sucesso: Asset carregado e integridade verificada."
    except FileNotFoundError:
        return False, "Erro: Arquivo não encontrado."
    except Exception as e:
        # Captura falhas de carregamento (ex: formato inválido, corrupção)
        return False, f"Erro de carregamento/formato: {e}"

# --- Execução do Experimento ---
ORIGINAL_FILE = "audio_original.wav"
MODIFIED_FILE = "audio_modified.wav"

# 1. Criação do arquivo original (bytes sintéticos)
with open(ORIGINAL_FILE, 'wb') as f:
    f.write(ORIGINAL_CONTENT_BYTES)

# 2. Verificação inicial (Deve passar)
print("--- Teste 1: Arquivo Original (Integridade OK) ---")
success, message = load_and_verify_asset(ORIGINAL_FILE, AUTHORIZED_HASH)
print(f"Resultado: {message}")
assert success, "Teste 1 falhou: O arquivo original deveria ser carregado com sucesso."

# 3. Criação do arquivo modificado (alterando um byte)
MODIFIED_CONTENT_BYTES = b"This is the MODIFIED audio data for the game!" # Alteração intencional
with open(MODIFIED_FILE, 'wb') as f:
    f.write(MODIFIED_CONTENT_BYTES)

# 4. Verificação do arquivo modificado (Deve falhar e abortar)
print("\n--- Teste 2: Arquivo Modificado (Integridade FALHA) ---")
success_mod, message_mod = load_and_verify_asset(MODIFIED_FILE, AUTHORIZED_HASH)
print(f"Resultado: {message_mod}")
assert not success_mod, "Teste 2 falhou: O arquivo modificado deveria ser detectado como inválido."

# Limpeza
os.remove(ORIGINAL_FILE)
os.remove(MODIFIED_FILE)
print("\nExperimento concluído com sucesso. A alteração foi detectada e a reprodução foi impedida.")