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
            return False, "Erro: Pacote JSON malformado."

        # Campos obrigatórios no protocolo seguro
        required_fields = ["token", "timestamp", "nonce", "payload", "signature"]
        if not all(field in packet for field in required_fields):
            return False, "Erro: Campos de segurança ausentes no pacote."

        token = packet["token"]
        timestamp = packet["timestamp"]
        nonce = packet["nonce"]
        payload_dict = packet["payload"]
        signature = packet["signature"]

        # 1. Autenticação de Sessão
        if token not in self.sessions:
            return False, "Acesso Negado: Cliente não autenticado ou token inválido."

        session = self.sessions[token]
        username = session["user"]
        role = session["role"]

        # 2. Proteção contra Replay (Janela de tempo de 5 segundos)
        current_time = time.time()
        if abs(current_time - timestamp) > 5.0:
            return False, "Erro de Segurança: Timestamp fora da janela permitida (Replay Attack mitigado)."

        if nonce in self.used_nonces:
            return False, "Erro de Segurança: Nonce já utilizado (Replay Attack bloqueado)."
        
        self.used_nonces.add(nonce)

        # 3. Verificação de Integridade via HMAC sobre o payload serializado
        payload_bytes = json.dumps(payload_dict, sort_keys=True).encode("utf-8")
        if not self.sec_mgr.verify_signature(payload_bytes, signature):
            return False, "Erro de Integridade: Assinatura HMAC inválida (Mensagem adulterada em trânsito)."

        # 4. Processamento de Comandos e Controle de Acesso (RBAC no Servidor)
        msg_type = payload_dict.get("type")
        content = payload_dict.get("content", "")

        if msg_type == "command":
            cmd_name = payload_dict.get("command")
            if cmd_name == "ban":
                # Verificação estrita de papel no servidor (ignora o que o cliente diz)
                if role != "moderator":
                    return False, f"Acesso Negado: Usuário '{username}' com papel '{role}' não tem permissão para executar o comando 'ban'."
                return True, f"[SERVIDOR] Sucesso: Moderator {username} baniu o jogador alvo."
            else:
                return False, f"Erro: Comando desconhecido '{cmd_name}'."

        elif msg_type == "chat":
            return True, f"[CHAT] {username}: {content}"

        return False, "Erro: Tipo de mensagem desconhecido."


# ==========================================
# 3. TESTES AUTOMATIZADOS (CENÁRIOS DE SUCESSO E ATAQUE)
# ==========================================

def run_tests():
    secret_key = b"super_secret_game_server_key_2026"
    server = GameServer(secret_key)
    sec_mgr = SecurityManager(secret_key)

    print("=== INICIANDO TESTES DE SEGURANÇA DO CANAL DE TEXTO ===")

    # Helper para montar pacotes válidos
    def create_packet(token, payload):
        timestamp = time.time()
        nonce = str(time.time_ns()) + "_" + str(hash(json.dumps(payload)))
        payload_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
        signature = sec_mgr.generate_signature(payload_bytes)
        return json.dumps({
            "token": token,
            "timestamp": timestamp,
            "nonce": nonce,
            "payload": payload,
            "signature": signature
        })

    # Cenário 1: Mensagem de chat legítima (Alice - Player)
    packet_1 = create_packet("token_user_alice", {"type": "chat", "content": "Olá a todos!"})
    success, resp = server.process_message(packet_1)
    print(f"Cenário 1 (Chat Legítimo): {resp}")
    assert success, "Deveria permitir chat legítimo"

    # Cenário 2: Cliente não autenticado (Token inválido)
    packet_2 = create_packet("token_falso_malicioso", {"type": "chat", "content": "Hack!"})
    success, resp = server.process_message(packet_2)
    print(f"Cenário 2 (Cliente Não Autenticado): {resp}")
    assert not success, "Deveria bloquear token inválido"

    # Cenário 3: Tentativa de adulteração em trânsito (Tampering)
    # Alice assina uma mensagem, mas o atacante modifica o conteúdo no meio do caminho sem refazer o HMAC
    payload_original = {"type": "chat", "content": "Comprei uma espada"}
    packet_tampered_obj = json.loads(create_packet("token_user_alice", payload_original))
    # Atacante altera o payload mas mantém a assinatura antiga
    packet_tampered_obj["payload"]["content"] = "Comprei 10000 de ouro (roubado)"
    success, resp = server.process_message(json.dumps(packet_tampered_obj))
    print(f"Cenário 3 (Tampering detectado via HMAC): {resp}")
    assert not success, "Deveria bloquear alteração de conteúdo em trânsito"

    # Cenário 4: Comando não autorizado (Player tentando banir)
    # Mallory (player) tenta enviar um pacote de comando 'ban'
    packet_unauth_cmd = create_packet("token_user_mallory", {"type": "command", "command": "ban", "target": "Alice"})
    success, resp = server.process_message(packet_unauth_cmd)
    print(f"Cenário 4 (RBAC - Comando não autorizado): {resp}")
    assert not success, "Deveria impedir jogador comum de executar comando de moderador"

    # Cenário 5: Comando autorizado (Moderator executando ban)
    packet_auth_cmd = create_packet("token_user_bob", {"type": "command", "command": "ban", "target": "Mallory"})
    success, resp = server.process_message(packet_auth_cmd)
    print(f"Cenário 5 (RBAC - Comando autorizado): {resp}")
    assert success, "Deveria permitir moderador executar comando 'ban'"

    # Cenário 6: Replay Attack (Reutilização de pacote)
    # Reutilizamos o packet_1 capturado anteriormente
    success, resp = server.process_message(packet_1)
    print(f"Cenário 6 (Replay Attack bloqueado por Nonce): {resp}")
    assert not success, "Deveria bloquear replay attack devido ao nonce já utilizado"

    print("\n=== TODOS OS CENÁRIOS DE SEGURANÇA FORAM VALIDADOS COM SUCESSO! ===")

if __name__ == "__main__":
    run_tests()