py path=chat_security_test.py
import hmac
import hashlib
import time
import json
from typing import Dict, Any, Tuple

# ==========================================
# 1. COMPONENTE DE CRIPTOGRAFIA E SEGURANÇA
# ==========================================

class SecurityManager:
    def __init__(self, secret_key: bytes):
        self.secret_key = secret_key

    def generate_signature(self, payload: bytes) -> str:
        """Gera um HMAC-SHA256 para garantir a integridade e autenticidade da mensagem."""
        return hmac.new(self.secret_key, payload, hashlib.sha256).hexdigest()

    def verify_signature(self, payload: bytes, signature: str) -> bool:
        """Verifica a assinatura HMAC em tempo constante para evitar timing attacks."""
        expected = self.generate_signature(payload)
        return hmac.compare_digest(expected, signature)


# ==========================================
# 2. MODELO DO SERVIDOR DE CHAT E JOGO
# ==========================================

class GameServer:
    def __init__(self, secret_key: bytes):
        self.sec_mgr = SecurityManager(secret_key)
        self.used_nonces: set = set()  # Proteção contra Replay Attacks
        
        # Base de dados simulada de sessões ativas e papéis (RBAC)
        self.sessions = {
            "token_user_alice": {"user": "Alice", "role": "player"},
            "token_user_bob": {"user": "Bob", "role": "moderator"},
            "token_user_mallory": {"user": "Mallory", "role": "player"}
        }

    def process_message(self, raw_packet: str) -> Tuple[bool, str]:
        """
        Processa um pacote recebido do cliente aplicando:
        1. Deserialização e validação estrutural
        2. Autenticação de Sessão (Token)
        3. Proteção contra Replay (Nonce + Timestamp)
        4. Verificação de Integridade (HMAC)
        5. Controle de Acesso e Sanitização para Comandos
        """
        try:
            packet = json.loads(raw_packet)
        except json.JSONDecodeError:
            return False, "REJECTED: Invalid JSON format"

        # Extração de campos do pacote
        token = packet.get("token")
        timestamp = packet.get("timestamp")
        nonce = packet.get("nonce")
        command = packet.get("command")
        args = packet.get("args", [])
        signature = packet.get("signature")

        # 1. Autenticação de Sessão
        if token not in self.sessions:
            return False, "REJECTED: Unauthenticated session or invalid token"

        user_info = self.sessions[token]
        username = user_info["user"]
        role = user_info["role"]

        # 2. Proteção contra Replay (Verificação de timestamp e nonce)
        current_time = time.time()
        if timestamp is None or abs(current_time - timestamp) > 5.0: # Janela de 5 segundos
            return False, "REJECTED: Expired or invalid timestamp (Replay prevention)"
        
        if nonce in self.used_nonces:
            return False, "REJECTED: Nonce already used (Replay attack detected)"
        
        self.used_nonces.add(nonce)

        # 3. Verificação de Integridade (Reconstrução do payload assinado)
        # O payload assinado deve incluir dados críticos para evitar tampering de parâmetros
        payload_dict = {
            "token": token,
            "timestamp": timestamp,
            "nonce": nonce,
            "command": command,
            "args": args
        }
        payload_bytes = json.dumps(payload_dict, sort_keys=True).encode('utf-8')

        if not signature or not self.sec_mgr.verify_signature(payload_bytes, signature):
            return False, "REJECTED: HMAC signature mismatch (Tampering detected)"

        # 4. Prevenção de Comandos Não Autorizados e Controle de Acesso (RBAC)
        allowed_commands_player = ["chat", "emote"]
        allowed_commands_mod = ["chat", "emote", "kick", "ban"]

        if role == "player" and command not in allowed_commands_player:
            return False, f"FORBIDDEN: User '{username}' with role '{role}' cannot execute '{command}'"
        
        if role == "moderator" and command not in allowed_commands_mod:
            return False, f"FORBIDDEN: Command '{command}' not recognized"

        # Execução bem-sucedida do comando/mensagem
        return True, f"ACCEPTED: Executed command '{command}' for '{username}' with args {args}"


# ==========================================
# 3. CLIENTE DE JOGO (SIMULAÇÃO DE ENVIO)
# ==========================================

class GameClient:
    def __init__(self, token: str, secret_key: bytes):
        self.token = token
        self.sec_mgr = SecurityManager(secret_key)
        self.nonce_counter = 0

    def create_packet(self, command: str, args: list) -> str:
        self.nonce_counter += 1
        timestamp = time.time()
        nonce = f"nonce_{self.nonce_counter}_{timestamp}"

        payload_dict = {
            "token": self.token,
            "timestamp": timestamp,
            "nonce": nonce,
            "command": command,
            "args": args
        }
        payload_bytes = json.dumps(payload_dict, sort_keys=True).encode('utf-8')
        signature = self.sec_mgr.generate_signature(payload_bytes)

        packet = payload_dict.copy()
        packet["signature"] = signature
        return json.dumps(packet)


# ==========================================
# 4. SUÍTE DE TESTES E VALIDAÇÃO DOS CENÁRIOS
# ==========================================

def run_tests():
    secret_key = b"super_secret_game_server_key_2026"
    server = GameServer(secret_key)

    alice_client = GameClient("token_user_alice", secret_key)
    mallory_client = GameClient("token_user_mallory", secret_key)

    print("=== INICIANDO TESTES DE SEGURANÇA DO CANAL DE TEXTO ===\n")

    # Cenário 1: Mensagem legítima de usuário autenticado
    pkt1 = alice_client.create_packet("chat", ["Hello world!"])
    success, msg = server.process_message(pkt1)
    print(f"[Cenário 1 - Legítimo]: {msg}")
    assert success, "Deveria ter aceitado mensagem legítima"

    # Cenário 2: Cliente não autenticado (Token inválido/inexistente)
    fake_client = GameClient("token_fake_hacker", secret_key)
    pkt2 = fake_client.create_packet("chat", ["Hacking the mainframe"])
    success, msg = server.process_message(pkt2)
    print(f"[Cenário 2 - Não Autenticado]: {msg}")
    assert not success, "Deveria bloquear cliente não autenticado"

    # Cenário 3: Alteração de conteúdo em trânsito (Tampering / HMAC mismatch)
    pkt3_legit = alice_client.create_packet("chat", ["Give me 100 gold"])
    # Mallory intercepta e altera o argumento no JSON sem recalcular o HMAC
    packet_data = json.loads(pkt3_legit)
    packet_data["args"] = ["Give me 1000000 gold"]
    pkt3_tampered = json.dumps(packet_data)
    
    success, msg = server.process_message(pkt3_tampered)
    print(f"[Cenário 3 - Tampering Detectado]: {msg}")
    assert not success, "Deveria rejeitar mensagem com conteúdo alterado"

    # Cenário 4: Execução de comando não autorizado (RBAC Violation)
    # Alice é 'player' e tenta executar 'ban'
    pkt4 = alice_client.create_packet("ban", ["Mallory"])
    success, msg = server.process_message(pkt4)
    print(f"[Cenário 4 - Comando Não Autorizado]: {msg}")
    assert not success, "Deveria impedir jogador comum de executar comando de moderador"

    # Cenário 5: Replay Attack (Reutilização de pacote interceptado)
    pkt5_legit = alice_client.create_packet("chat", ["Repeating myself"])
    # Servidor processa a primeira vez com sucesso
    s1, m1 = server.process_message(pkt5_legit)
    # Mallory tenta reenviar exatamente o mesmo pacote (replay)
    s2, m2 = server.process_message(pkt5_legit)
    print(f"[Cenário 5 - Replay Attack]: {m2}")
    assert not s2, "Deveria bloquear replay attack devido ao nonce já utilizado"

    print("\n=== TODOS OS CENÁRIOS DE SEGURANÇA FORAM VALIDADOS COM SUCESSO! ===")

if __name__ == "__main__":
    run_tests()