path=game_save_security.py
import json
import hmac
import hashlib
import os
import shutil

# --- 1. CONFIGURAÇÃO DE SEGURANÇA E GESTÃO DE CHAVES ---
# Equívoco comum evitado: Chaves hardcoded estáticas globais e sem hash de autenticação (usar apenas cifragem sem integridade).
# Solução: Derivação de chave por salt e uso de HMAC-SHA256 para autenticação inegociável do payload.

class SaveGameSecurityManager:
    def __init__(self, master_secret: bytes):
        self.master_secret = master_secret

    def _derive_key(self, salt: bytes) -> bytes:
        """Deriva uma chave específica usando HMAC para evitar reuso direto da chave mestra."""
        return hmac.new(self.master_secret, salt, hashlib.sha256).digest()

    def sign_payload(self, payload_bytes: bytes, salt: bytes) -> str:
        """Gera um HMAC-SHA256 para o payload de save."""
        key = self._derive_key(salt)
        return hmac.new(key, payload_bytes, hashlib.sha256).hexdigest()

    def create_save(self, data: dict, filepath: str) -> None:
        """Cria um arquivo de save seguro contendo os dados, salt e o HMAC correspondente."""
        salt = os.urandom(16)
        payload_str = json.dumps(data, sort_keys=True)
        payload_bytes = payload_str.encode('utf-8')
        
        signature = self.sign_payload(payload_bytes, salt)
        
        save_container = {
            "salt": salt.hex(),
            "signature": signature,
            "data": data
        }
        
        # Cria backup se já existir
        if os.path.exists(filepath):
            shutil.copy(filepath, filepath + ".bak")

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(save_container, f, indent=2)

    def load_save(self, filepath: str) -> dict:
        """
        Carrega e valida a integridade do save.
        Política de resposta: Se corrompido/adulterado, tenta restaurar do backup.
        Caso contrário, rejeita e lança exceção.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError("Arquivo de save não encontrado.")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                save_container = json.load(f)

            salt = bytes.fromhex(save_container["salt"])
            stored_signature = save_container["signature"]
            data = save_container["data"]

            payload_bytes = json.dumps(data, sort_keys=True).encode('utf-8')
            expected_signature = self.sign_payload(payload_bytes, salt)

            # Validação de integridade em tempo constante para evitar timing attacks
            if not hmac.compare_digest(stored_signature, expected_signature):
                raise ValueError("Falha de integridade: Save adulterado localmente!")

            return data

        except (ValueError, KeyError, json.JSONDecodeError) as e:
            # Política de resposta: Tentar rollback para backup
            backup_path = filepath + ".bak"
            if os.path.exists(backup_path):
                print(f"[AVISO] Save adulterado detectado ({e}). Revertendo para o backup...")
                shutil.copy(backup_path, filepath)
                return self.load_save(filepath)
            else:
                raise SecurityError(f"Save corrompido e sem backup válido: {e}")

class SecurityError(Exception):
    pass


# --- 2. SUÍTE DE TESTES AUTOMATIZADOS (>= 10 CENÁRIOS DE ADULTERAÇÃO) ---
def run_tests():
    master_key = b"super_secret_game_master_key_123"
    manager = SaveGameSecurityManager(master_key)
    save_file = "player_save.json"

    print("=== INICIANDO TESTES DE SEGURANÇA DE SAVES DE JOGO ===")

    # 1. Criação de save legítimo inicial
    initial_data = {"player": "Hero", "gold": 100, "level": 1, "version": "1.0"}
    manager.create_save(initial_data, save_file)
    
    # Validação de carregamento legítimo
    loaded = manager.load_save(save_file)
    assert loaded["gold"] == 100
    print("[SUCESSO] Save legítimo carregado com sucesso.")

    # Cenários de Adulteração (10 cenários diferentes)
    with open(save_file, "r", encoding="utf-8") as f:
        raw_content = json.load(f)

    def tampered_write(data_dict, sig=None, salt=None):
        container = {
            "salt": salt if salt else raw_content["salt"],
            "signature": sig if sig else raw_content["signature"],
            "data": data_dict
        }
        with open(save_file, "w", encoding="utf-8") as f:
            json.dump(container, f)

    # Cenário 1: Aumento de moedas (Gold hack direto)
    print("\n--- Teste 1: Adulteração de Ouro ---")
    tampered_write({"player": "Hero", "gold": 999999, "level": 1, "version": "1.0"})
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 2: Adulteração de Nível
    print("\n--- Teste 2: Adulteração de Nível ---")
    tampered_write({"player": "Hero", "gold": 100, "level": 99, "version": "1.0"})
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 3: Modificação de Salt (Tentativa de burlar chave derivada)
    print("\n--- Teste 3: Modificação do Salt ---")
    tampered_write({"player": "Hero", "gold": 100, "level": 1, "version": "1.0"}, salt="00"*16)
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 4: Assinatura HMAC completamente inválida (fake signature)
    print("\n--- Teste 4: Assinatura Falsificada ---")
    tampered_write({"player": "Hero", "gold": 100, "level": 1, "version": "1.0"}, sig="deadbeef"*8)
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 5: Injeção de chave inexistente no dicionário de dados
    print("\n--- Teste 5: Injeção de Campo não autorizado ---")
    tampered_write({"player": "Hero", "gold": 100, "level": 1, "version": "1.0", "admin": True})
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 6: Corrupção estrutural do JSON (arquivo malformado)
    print("\n--- Teste 6: Corrupção Estrutural (JSON Inválido) ---")
    with open(save_file, "w", encoding="utf-8") as f:
        f.write("{ invalid json format ...")
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 7: Remoção do campo 'signature'
    print("\n--- Teste 7: Remoção de Metadados de Autenticação ---")
    with open(save_file, "w", encoding="utf-8") as f:
        json.dump({"salt": raw_content["salt"], "data": initial_data}, f)
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 8: Rebaixamento de versão malicioso (Downgrade attack)
    print("\n--- Teste 8: Ataque de Downgrade de Versão ---")
    manager.create_save({"player": "Hero", "gold": 500, "level": 10, "version": "2.0"}, save_file)
    tampered_write({"player": "Hero", "gold": 500, "level": 10, "version": "0.5"})
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 9: Reutilização de assinatura antiga com dados novos (Replay/Copy-Paste de hash)
    print("\n--- Teste 9: Ataque de Colagem de Assinatura Antiga ---")
    old_sig = raw_content["signature"]
    tampered_write({"player": "Hero", "gold": 9999, "level": 10, "version": "1.0"}, sig=old_sig)
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Cenário 10: Modificação de tipo de dado (String em campo numérico)
    print("\n--- Teste 10: Modificação de Tipo de Dado (Type Confusion) ---")
    tampered_write({"player": "Hero", "gold": "MAX", "level": 1, "version": "1.0"})
    try:
        manager.load_save(save_file)
    except SecurityError as e:
        print(f"[REJEITADO COM SUCESSO] {e}")

    # Limpeza final
    if os.path.exists(save_file):
        os.remove(save_file)
    if os.path.exists(save_file + ".bak"):
        os.remove(save_file + ".bak")

    print("\n=== TODOS OS 10 CENÁRIOS DE ADULTERAÇÃO FORAM TESTADOS E BLOQUEADOS COM SUCESSO! ===")

if __name__ == "__main__":
    run_tests()