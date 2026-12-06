import hmac
import hashlib
import time
import json

class SecureGameEventProtocol:
    def __init__(self, client_id: str, shared_secret: bytes, session_id: str = "sess_default"):
        self.client_id = client_id
        self.secret = shared_secret
        self.session_id = session_id
        self.client_nonce = 0
        self.max_time_drift_ms = 5000  # 5 segundos em milissegundos

    def reset_session(self, new_session_id: str):
        """Reseta a sessão e reinicia o contador de nonce com segurança (Handshake)."""
        self.session_id = new_session_id
        self.client_nonce = 0

    def create_event(self, action: str, data: dict, custom_timestamp_ms: int = None) -> dict:
        self.client_nonce += 1
        # Usando inteiros (milissegundos) para evitar inconsistências de ponto flutuante entre plataformas
        timestamp_ms = custom_timestamp_ms if custom_timestamp_ms is not None else int(time.time() * 1000)
        
        # Estrutura unificada completa para assinatura canônica (evita Parameter Pollution por concatenação linear)
        payload_dict = {
            "client_id": self.client_id,
            "session_id": self.session_id,
            "nonce": self.client_nonce,
            "timestamp_ms": timestamp_ms,
            "action": action,
            "data": data
        }
        
        # Serialização canônica determinística de toda a payload
        canonical_payload = json.dumps(payload_dict, sort_keys=True, separators=(',', ':'))
        
        # Assinatura HMAC-SHA256 sobre a string JSON canônica
        signature = hmac.new(
            self.secret,
            canonical_payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        return {
            **payload_dict,
            "signature": signature
        }

class SecureGameServer:
    def __init__(self, shared_secret: bytes, max_time_drift_ms: int = 5000):
        self.secret = shared_secret
        self.max_time_drift_ms = max_time_drift_ms
        # Armazena o estado por client_id: {"session_id": str, "last_nonce": int}
        self.client_states = {}

    def handle_handshake(self, client_id: str, session_id: str) -> bool:
        """Processa o handshake inicial ou de reconexão do cliente, resetando o nonce com segurança."""
        self.client_states[client_id] = {
            "session_id": session_id,
            "last_nonce": 0
        }
        return True

    def verify_event(self, event: dict) -> bool:
        client_id = event.get("client_id")
        session_id = event.get("session_id")
        nonce = event.get("nonce")
        timestamp_ms = event.get("timestamp_ms")
        action = event.get("action")
        data = event.get("data")
        received_signature = event.get("signature")

        if not all([client_id, session_id, nonce is not None, timestamp_ms is not None, action, data, received_signature]):
            return False

        # Verifica se o cliente realizou handshake
        if client_id not in self.client_states:
            return False

        client_state = self.client_states[client_id]

        # Valida se a sessão corresponde à sessão ativa
        if client_state["session_id"] != session_id:
            return False

        # Validação de Nonce estritamente sequencial e isolada por cliente/sessão
        if nonce <= client_state["last_nonce"]:
            return False

        # Validação de Drift de Tempo (Janela baseada em milissegundos inteiros)
        current_time_ms = int(time.time() * 1000)
        if abs(current_time_ms - timestamp_ms) > self.max_time_drift_ms:
            return False

        # Recriação da payload canônica idêntica à gerada no cliente
        payload_dict = {
            "client_id": client_id,
            "session_id": session_id,
            "nonce": nonce,
            "timestamp_ms": timestamp_ms,
            "action": action,
            "data": data
        }
        canonical_payload = json.dumps(payload_dict, sort_keys=True, separators=(',', ':'))

        expected_signature = hmac.new(
            self.secret,
            canonical_payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        # Comparação segura contra timing attacks
        if not hmac.compare_digest(expected_signature, received_signature):
            return False

        # Atualiza o estado do cliente
        client_state["last_nonce"] = nonce
        return True

def run_experiment():
    secret = b"chave_secreta_compartilhada_super_segura"
    server = SecureGameServer(secret)

    print("--- INICIANDO TESTE 1: Reconexão de Sessão (Handshake & Reset de Nonce) ---")
    client_a = SecureGameEventProtocol("player_a", secret, session_id="sess_001")
    server.handle_handshake("player_a", "sess_001")

    # Envia eventos na sessão 1
    ev1 = client_a.create_event("move", {"x": 10, "y": 20})
    assert server.verify_event(ev1) is True, "Primeiro evento da sessão 1 falhou!"
    
    ev2 = client_a.create_event("move", {"x": 15, "y": 25})
    assert server.verify_event(ev2) is True, "Segundo evento da sessão 1 falhou!"

    # Simula reconexão (Novo Handshake com nova sessão e reset de nonce)
    print("Cliente reconectando com nova sessão (sess_002)...")
    client_a.reset_session("sess_002")
    server.handle_handshake("player_a", "sess_002")

    # Evento com nonce reiniciado para 1 na nova sessão deve ser aceito
    ev_reconnect = client_a.create_event("spawn", {"zone": "forest"})
    assert server.verify_event(ev_reconnect) is True, "Falha na validação após reconexão legítima!"
    print("Reconexão e reset de nonce validados com sucesso!")

    print("\n--- INICIANDO TESTE 2: Proteção contra Parameter Pollution ---")
    # Tentativa de injetar delimitadores na string de dados para fraudar a assinatura
    malicious_data = {"name": "sword&nonce=999&fake=true"}
    ev_polluted = client_a.create_event("item", malicious_data)
    
    # O servidor deve calcular o hash canônico json.dumps garantindo que caracteres especiais sejam tratados como dados puros
    assert server.verify_event(ev_polluted) is True, "Falha ao validar dados legítimos contendo caracteres especiais."
    
    # Tentativa de ataque estrutural alterando o payload diretamente sem recalcular o HMAC
    ev_fake_pollution = ev_polluted.copy()
    ev_fake_pollution["data"] = {"name": "sword", "injected": "true"}
    assert server.verify_event(ev_fake_pollution) is False, "Falha de segurança: Ataque de Parameter Pollution aceito!"
    print("Proteção contra Parameter Pollution validada com sucesso!")

    print("\n--- INICIANDO TESTE 3: Avaliação de FAR (1000 Eventos Falsificados) ---")
    accepted_fakes = 0
    total_fakes = 1000
    base_event = client_a.create_event("action", {"type": "attack"})

    for i in range(total_fakes):
        fake_event = base_event.copy()
        if i % 3 == 0:
            # Replay de nonce antigo
            fake_event["nonce"] = 1
        elif i % 3 == 1:
            # Timestamp fora da janela de drift (antigo ou futuro)
            fake_event["timestamp_ms"] = int(time.time() * 1000) + 100000
        else:
            # Assinatura adulterada
            fake_event["signature"] = "f" * 64

        if server.verify_event(fake_event):
            accepted_fakes += 1

    far = (accepted_fakes / total_fakes) * 100
    print(f"Total de eventos falsificados testados: {total_fakes}")
    print(f"Eventos falsificados aceitos indevidamente: {accepted_fakes}")
    print(f"Taxa de Aceitação Falsa (FAR): {far:.2f}%")

    assert far <= 5.0, f"FAR muito alta: {far}%."
    print("\n[SUCESSO] Protocolo validado com sucesso em todos os cenários de segurança!")

if __name__ == "__main__":
    run_experiment()