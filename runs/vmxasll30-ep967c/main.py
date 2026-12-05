import json
import hashlib
import os

CONFIG_FILE = "config.json"
INTEGRITY_FILE = "integrity.json"

def calculate_sha256(filepath: str) -> str:
    """Calcula o hash SHA-256 de um arquivo."""
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()
    except FileNotFoundError:
        print(f"ERRO: Arquivo não encontrado em {filepath}")
        return ""

def setup_files():
    """Cria arquivos iniciais válidos."""
    # Configuração inicial
    config_data = {"difficulty": "medium", "max_level": 10}
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config_data, f, indent=4)
    
    # Calcula o hash inicial
    initial_hash = calculate_sha256(CONFIG_FILE)
    
    # Armazena o hash esperado no arquivo de integridade
    integrity_data = {"config_hash": initial_hash}
    with open(INTEGRITY_FILE, 'w') as f:
        json.dump(integrity_data, f, indent=4)
    
    print("--- Setup inicial concluído. Arquivos válidos criados. ---")

def verify_integrity() -> bool:
    """Verifica se o hash do config.json corresponde ao registrado em integrity.json."""
    try:
        # 1. Ler hash esperado
        with open(INTEGRITY_FILE, 'r') as f:
            integrity_data = json.load(f)
        expected_hash = integrity_data.get("config_hash")
        
        if not expected_hash:
            print("ERRO DE INTEGRIDADE: Hash esperado ausente no metadado.")
            return False

        # 2. Calcular hash atual
        current_hash = calculate_sha256(CONFIG_FILE)
        
        # 3. Comparar
        if current_hash == expected_hash:
            print("VERIFICAÇÃO DE INTEGRIDADE: SUCESSO. Arquivos íntegros.")
            return True
        else:
            # Falha de carregamento conforme critério
            print("\n!!! FALHA CRÍTICA DE INTEGRIDADE !!!")
            print(f"Hash Esperado: {expected_hash}")
            print(f"Hash Atual:   {current_hash}")
            print("Carregamento do jogo BLOQUEADO devido a adulteração de configuração.")
            return False
            
    except FileNotFoundError as e:
        print(f"ERRO FATAL: Arquivo de metadados não encontrado: {e}")
        return False
    except json.JSONDecodeError:
        print("ERRO FATAL: Arquivo de metadados de integridade corrompido (JSON inválido).")
        return False

def test_tampering():
    """Testa a alteração de um parâmetro e verifica a falha de carregamento (100%)."""
    print("\n=======================================================")
    print("TESTE 1: Carregamento com arquivos íntegros (Esperado: Sucesso)")
    if verify_integrity():
        print("Teste 1 OK.")
    else:
        print("Teste 1 FALHOU (Não deveria falhar).")

    # --- Ataque: Alterar um parâmetro de configuração ---
    print("\n=======================================================")
    print("TESTE 2: Tentativa de adulteração (Esperado: Falha de Integridade)")
    
    # Modifica o arquivo de configuração
    with open(CONFIG_FILE, 'r') as f:
        config_data = json.load(f)
    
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


if __name__ == "__main__":
    # Limpeza e Setup inicial
    if os.path.exists(CONFIG_FILE):
        os.remove(CONFIG_FILE)
    if os.path.exists(INTEGRITY_FILE):
        os.remove(INTEGRITY_FILE)
        
    setup_files()
    
    # Executa os testes
    test_tampering()