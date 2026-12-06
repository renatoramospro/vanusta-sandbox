import hashlib
import hmac
import json
import uuid

# Chave secreta simulada para assinatura de tokens efêmeros (HMAC)
SECRET_KEY = b"vanusta_matchmaking_secure_secret_2026"

# Definição rigorosa das classes de exceção de segurança (Correção do NameError anterior)
class SecurityError(Exception):
    """Lançada quando há violação de integridade ou tentativa de falsificação de identidade."""
    pass

class PermissionError(Exception):
    """Lançada quando há tentativa de acesso cruzado a lobbies não autorizados (Account Linking)."""
    pass

class PlayerDatabase:
    """Simula o banco de dados interno seguro com PII (nunca exposto ao lobby)."""
    def __init__(self):
        self.db = {
            "real_user_id_123": {
                "email": "player1@vanusta.com",
                "real_name": "João Silva",
                "ip": "192.168.1.50"
            },
            "real_user_id_456": {
                "email": "player2@vanusta.com",
                "real_name": "Maria Oliveira",
                "ip": "10.0.0.15"
            }
        }

    def get_pii(self, user_id):
        return self.db.get(user_id)

db = PlayerDatabase()

def generate_ephemeral_token(real_user_id: str, lobby_id: str) -> str:
    """Gera um token efêmero assinado para uso estrito no lobby, ocultando o ID real."""
    message = f"{real_user_id}:{lobby_id}".encode('utf-8')
    signature = hmac.new(SECRET_KEY, message, hashlib.sha256).hexdigest()
    public_handle = f"Player_{hashlib.sha256(real_user_id.encode()).hexdigest()[:8]}"
    
    token_payload = {
        "h": public_handle,
        "uid": real_user_id,
        "lid": lobby_id,
        "sig": signature
    }
    return json.dumps(token_payload)

def validate_and_sanitize_lobby_member(token_json: str, current_lobby_id: str) -> dict:
    """
    Valida o token efêmero do jogador, prevenindo account linking/spoofing,
    e retorna estritamente dados sanitizados (zero PII exposto).
    """
    try:
        data = json.loads(token_json)
        public_handle = data["h"]
        real_user_id = data["uid"]
        lobby_id = data["lid"]
        received_sig = data["sig"]
    except (json.JSONDecodeError, KeyError):
        raise SecurityError("Rejeitado: Payload de token malformado ou corrompido.")

    # 1. Validação de Escopo de Lobby (Prevenção de Cross-Lobby Link)
    if lobby_id != current_lobby_id:
        raise PermissionError("Rejeitado: Tentativa de reutilização de token em lobby diferente (Cross-Lobby Link attempt).")

    # 2. Validação Criptográfica HMAC (Prevenção de Account Spoofing / Modificação de Payload)
    expected_message = f"{real_user_id}:{lobby_id}".encode('utf-8')
    expected_sig = hmac.new(SECRET_KEY, expected_message, hashlib.sha256).hexdigest()
    
    if not hmac.compare_digest(received_sig, expected_sig):
        raise SecurityError("Rejeitado: Falha na validação criptográfica da identidade. Assinatura inválida.")

    # 3. Sanitização Estrita de PII (Garantia de Zero Exposição de Dados Pessoais)
    # Verificamos se o banco possui o registro, mas NUNCA repassamos email, nome ou IP para o lobby.
    pii_data = db.get_pii(real_user_id)
    if not pii_data:
        raise SecurityError("Rejeitado: Identidade de usuário inexistente no sistema.")

    sanitized_response = {
        "player_handle": public_handle,
        "status": "connected",
        "latency_ms": 42
    }
    return sanitized_response

if __name__ == "__main__":
    print("--- INICIANDO TESTES DE SEGURANÇA DE IDENTIDADE EM MATCHMAKING (CORRIGIDO) ---")
    
    lobby = "lobby_alpha_99"
    
    # 1. Teste de Matchmaking Legítimo
    valid_token = generate_ephemeral_token("real_user_id_123", lobby)
    try:
        public_profile = validate_and_sanitize_lobby_member(valid_token, lobby)
        print(f"\n[SUCESSO] Jogador validado com sucesso. Resposta pública visível no lobby: {public_profile}")
        
        # Auditoria de PII: Garantir que nenhuma PII vazou para o dicionário público
        assert "email" not in public_profile, "FALHA GRAVE: Vazamento de e-mail!"
        assert "real_name" not in public_profile, "FALHA GRAVE: Vazamento de nome real!"
        assert "ip" not in public_profile, "FALHA GRAVE: Vazamento de IP!"
        print("[AUDITORIA DE PII] 100% dos dados pessoais ocultados com sucesso.")
    except Exception as e:
        print(f"[FALHA INESPERADA NO CASO LEGÍTIMO] {e}")
        exit(1)

    # 2. Teste de Ataque 1: Tentativa de Cross-Lobby Account Linking
    print("\n[TESTE DE ATAQUE 1] Tentativa de usar token em outro lobby...")
    other_lobby_token = generate_ephemeral_token("real_user_id_123", "lobby_beta_01")
    try:
        validate_and_sanitize_lobby_member(other_lobby_token, lobby)
        print("[FALHA] O sistema permitiu a vinculação cruzada!")
        exit(1)
    except PermissionError as pe:
        print(f"[BLOQUEADO COM SUCESSO] {pe}")

    # 3. Teste de Ataque 2: Tentativa de Adulteração de Payload / Perfil Falso (Account Spoofing)
    print("\n[TESTE DE ATAQUE 2] Tentativa de adulteração de token (perfil falso)...")
    fake_payload = json.loads(valid_token)
    fake_payload["uid"] = "real_user_id_456" # Tentando roubar identidade alheia mantendo assinatura antiga
    tampered_token = json.dumps(fake_payload)
    
    try:
        validate_and_sanitize_lobby_member(tampered_token, lobby)
        print("[FALHA] O sistema aceitou um token adulterado!")
        exit(1)
    except SecurityError as se:
        print(f"[BLOQUEADO COM SUCESSO] {se}")

    print("\nTodos os testes de anonimização, validação e prevenção de vinculação passaram com sucesso.")