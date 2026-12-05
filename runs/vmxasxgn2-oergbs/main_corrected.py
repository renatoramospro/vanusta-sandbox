import json
import hashlib
import hmac
import os
from typing import Optional

CONFIG_FILE = "config.json"
INTEGRITY_FILE = "integrity.json"
# Chave secreta simulada do sistema (NUNCA deve ser hardcoded em produção, mas é necessária para o experimento)
SECRET_KEY = b"super_secret_game_key_vanusta_2024" 

def calculate_sha256(filepath: str) -> Optional[str]:
    """Calcula o hash SHA-256 de um arquivo, retornando None em falha de I/O."""
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()
    except FileNotFoundError:
        print(f"[SECURITY_LOG] ERRO: Arquivo não encontrado em {filepath}")
        return None
    except Exception as e:
        print(f"[SECURITY_LOG] ERRO INESPERADO ao ler {filepath}: {e}")
        return None

def generate_hmac(data_hash: str) -> str:
    """Gera o HMAC-SHA256 usando a chave secreta."""
    return hmac.new(SECRET_KEY, data_hash.encode('utf-8'), hashlib.sha256).hexdigest()

def load_integrity_metadata() -> Optional[dict]:
    """Carrega metadados de integridade com tratamento robusto de erros de parsing."""
    try:
        with open(INTEGRITY_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("[SECURITY_LOG] ERRO: Arquivo de metadados de integridade não encontrado.")
        return None
    except json.JSONDecodeError:
        # Correção do Defeito 2: Tratamento seguro de JSON malformado
        print("[SECURITY_LOG] ERRO CRÍTICO: Arquivo de metadados de integridade corrompido (JSON inválido).")
        return None
    except Exception as e:
        print(f"[SECURITY_LOG] ERRO INESPERADO ao carregar metadados: {e}")
        return None

def setup_files():
    """Cria arquivos iniciais válidos e gera o HMAC correto."""
    config_data = {"difficulty": "medium", "max_level": 10}
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config_data, f, indent=4)
    
    initial_hash = calculate_sha256(CONFIG_FILE)
    if not initial_hash:
        print("Falha no setup inicial.")
        return

    # Gera o HMAC baseado no hash do conteúdo
    initial_hmac = generate_hmac(initial_hash)
    
    integrity_data = {"config_hash": initial_hash, "hmac_signature": initial_hmac}
    with open(INTEGRITY_FILE, 'w') as f:
        json.dump(integrity_data, f, indent=4)
    
    print("--- Setup inicial concluído. Arquivos válidos criados. ---")

def verify_integrity() -> bool:
    """Verifica a integridade usando HMAC e trata falhas de parsing."""
    metadata = load_integrity_metadata()
    if not metadata:
        return False # Falha se metadados não puderem ser carregados

    # 1. Calcular hash atual do config
    current_hash = calculate_sha256(CONFIG_FILE)
    if not current_hash:
        return False # Falha se config não puder ser lido

    # 2. Verificar se o hash corresponde ao registrado
    if current_hash != metadata.get("config_hash"):
        print("!!! FALHA CRÍTICA DE INTEGRIDADE !!! Hash do conteúdo não corresponde.")
        return False

    # 3. Recalcular HMAC e comparar com o registrado (Mitigação de Bypass)
    expected_hmac = metadata.get("hmac_signature")
    calculated_hmac = generate_hmac(current_hash)

    if calculated_hmac != expected_hmac:
        print("!!! FALHA CRÍTICA DE INTEGRIDADE !!! Assinatura HMAC inválida. Possível adulteração coordenada.")
        return False
    
    print("VERIFICAÇÃO DE INTEGRIDADE: SUCESSO. Arquivos íntegros.")
    return True

def test_tampering():
    """Executa o teste de adulteração (Teste 2)."""
    print("\n=======================================================")
    print("TESTE 2: Tentativa de adulteração (Esperado: Falha de Integridade)")
    
    # Modifica o arquivo de configuração
    try:
        with open(CONFIG_FILE, 'r') as f:
            config_data = json.load(f)
    except json.JSONDecodeError:
        print("Erro ao ler config.json para modificação.")
        return
    
    # Altera um parâmetro crítico
    config_data["difficulty"] = "impossible_hacker_mode" 
    
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config_data, f, indent=4)
    
    print(f"--> Configuração alterada: difficulty mudou para '{config_data['difficulty']}'")
    
    # Verifica a integridade após a alteração
    if not verify_integrity():
        print("Teste 2 OK: A alteração foi detectada e o carregamento foi impedido (100% de taxa de falha).")
    else:
        print("Teste 2 FALHOU: A alteração foi ignorada e o jogo carregou com dados adulterados.")
    
    print("=======================================================")

def test_bypass_attack():
    """
    Ataque de propósito: Tenta modificar config.json E integrity.json simultaneamente.
    Esperado: Falha, pois o atacante não conhece a SECRET_KEY para gerar o HMAC correto.
    """
    print("\n=======================================================")
    print("TESTE 3: Ataque de Bypass Coordenado (Esperado: Falha de Integridade)")
    
    # 1. Modifica config.json (como no Teste 2)
    try:
        with open(CONFIG_FILE, 'r') as f:
            config_data = json.load(f)
        config_data["difficulty"] = "hacked_bypass_attempt" 
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config_data, f, indent=4)
    except Exception:
        return

    # 2. Tenta modificar integrity.json, mas usa um HMAC INCORRETO (sem a chave secreta)
    # O atacante só pode mudar o hash do conteúdo, mas não o HMAC associado.
    try:
        with open(INTEGRITY_FILE, 'r') as f:
            metadata = json.load(f)
        
        # Recalcula o hash do novo config.json
        new_hash = calculate_sha256(CONFIG_FILE)
        
        # O atacante atualiza o hash, mas deixa o HMAC antigo (ou coloca um aleatório)
        metadata["config_hash"] = new_hash
        # O atacante NÃO pode calcular o novo HMAC, então ele falhará na verificação do HMAC
        
        with open(INTEGRITY_FILE, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        print("--> Arquivos adulterados (Hash atualizado, HMAC antigo mantido).")
    except Exception as e:
        print(f"Erro durante a simulação do ataque: {e}")
        return

    # Verifica a integridade: Deve falhar no passo 3 (HMAC)
    if not verify_integrity():
        print("Teste 3 OK: O HMAC impediu o bypass coordenado (100% de taxa de falha).")
    else:
        print("Teste 3 FALHOU: O sistema foi burlado pelo ataque coordenado.")
    print("=======================================================")


if __name__ == "__main__":
    # Limpeza e Setup inicial
    if os.path.exists(CONFIG_FILE): os.remove(CONFIG_FILE)
    if os.path.exists(INTEGRITY_FILE): os.remove(INTEGRITY_FILE)
        
    setup_files()
    
    # Executa os testes
    test_tampering()
    test_bypass_attack()