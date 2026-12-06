import hmac
import hashlib
import time
import json

class SecureGameEventProtocol:
    def __init__(self, client_id: str, shared_secret: bytes):
        self.client_id = client_id
        self.secret = shared_secret
        self.client_nonce = 0
        self.max_time_drift = 5.0  # Janela padrão de tolerância a drift

    def create_event(self, action: str, data: dict, custom_timestamp: float = None) -> dict:
        self.client_nonce += 1
        timestamp = custom_timestamp if custom_timestamp is not None else time.time()
        
        # Serialização canônica determinística para evitar vulnerabilidades de parsing e cross-platform
        canonical_data = json.dumps(data, sort_keys=True, separators=(',', ':'))
        payload_str = f"client={self.client_id}&nonce={self.client_nonce}&ts={timestamp}&action={action}&data={canonical_data}"
        
        # Assinatura HMAC-SHA256
        signature = hmac.new(
            self.secret,
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        return {
            "client_id": self.client_id,
            "nonce": self.client_nonce,
            "timestamp": timestamp,
            "action": action,
            "data": data,
            "signature": signature
        }

class SecureGameServer:
    def __init__(self, shared_secret: bytes, max_time_drift: float = 5.0):
        self.secret = shared_secret
        self.max_time_drift = max_time_drift
        # Estado isolado por cliente para suportar cenários multijogador concorrentes
        self.client_states = {}

    def verify_event(self, event: dict) -> bool:
        client_id = event.get("client_id")
        nonce = event.get("nonce")
        timestamp = event.get("timestamp")
        action = event.get("action")
        data = event.get("data")
        received_signature = event.get("signature")

        if not all([client_id, nonce, timestamp, action, data, received_signature]):
            return False  # Campos obrigatórios ausentes

        # Inicializa estado do cliente se for a primeira conexão
        if client_id not in self.client_states:
            self.client_states[client_id] = {"last_nonce": 0}

        client_state = self.client_states[client_id]

        # 1. Validação estrita de Nonce (Anti-Replay por cliente)
        if nonce <= client_state["last_nonce"]:
            return False  # Replay ou pacote fora de ordem detectado

        # 2. Validação de Timestamp (Tolerância de drift configurável)
        current_time = time.time()
        if abs(current_time - timestamp) > self.max_time_drift:
            return False  # Fora da janela de tolerância de tempo

        # 3. Reconstrução do payload canônico para recomputar o HMAC
        try:
            canonical_data = json.dumps(data, sort_keys=True, separators=(',', ':'))
            payload_str = f"client={client_id}&nonce={nonce}&ts={timestamp}&action={action}&data={canonical_data}"
        except (TypeError, ValueError):
            return False  # Falha na serialização de dados maliciosos

        expected_signature = hmac.new(
            self.secret,
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        # 4. Verificação de Integridade e Autenticidade (Constante no tempo)
        if not hmac.compare_digest(expected_signature, received_signature):
            return False  # Assinatura inválida (tampering detectado)

        # Atualiza o último nonce processado com sucesso para este cliente específico
        client_state["last_nonce"] = nonce
        return True

def run_experiment():
    shared_secret = b"chave_secreta_compartilhada_jogo_123"
    server = SecureGameServer(shared_secret, max_time_drift=5.0)

    print("--- INICIANDO TESTE 1: Multijogador Concorrente (Jogadores A e B) ---")
    client_a = SecureGameEventProtocol("player_A", shared_secret)
    client_b = SecureGameEventProtocol("player_B", shared_secret)

    success_a = 0
    success_b = 0

    # Simula envio alternado e concorrente de 50 eventos por jogador
    for i in range(50):
        ev_a = client_a.create_event("move", {"x": i, "y": i * 2})
        ev_b = client_b.create_event("attack", {"target": f"mob_{i}"})
        
        if server.verify_event(ev_a):
            success_a += 1
        if server.verify_event(ev_b):
            success_b += 1

    print(f"Eventos validados para Jogador A: {success_a}/50")
    print(f"Eventos validados para Jogador B: {success_b}/50")
    assert success_a == 50 and success_b == 50, "Falha na concorrência multijogador!"

    print("\n--- INICIANDO TESTE 2: Tolerância a Drift Leve de Relógio ---")
    client_drift = SecureGameEventProtocol("player_drift", shared_secret)
    # Simula cliente com relógio adiantado em 3 segundos (dentro da janela de 5s)
    drifted_time = time.time() + 3.0
    ev_drift = client_drift.create_event("jump", {"height": 1.5}, custom_timestamp=drifted_time)
    
    drift_accepted = server.verify_event(ev_drift)
    print(f"Evento com drift de +3s aceito: {drift_accepted}")
    assert drift_accepted is True, "Cliente com drift legítimo foi rejeitado indevidamente!"

    print("\n--- INICIANDO TESTE 3: Avaliação de FAR (1000 Eventos Falsificados) ---")
    accepted_fakes = 0
    total_fakes = 1000
    base_event = client_a.create_event("spell", {"name": "fireball"})

    for i in range(total_fakes):
        fake_event = base_event.copy()
        
        if i % 4 == 0:
            # Replay puro
            pass
        elif i % 4 == 1:
            # Modificação de payload estruturado (tentando burlar serialização canônica)
            fake_event["data"] = {"name": "fireball", "bonus": i}
        elif i % 4 == 2:
            # Fora da janela de tempo (drift excessivo de +10s)
            fake_event["timestamp"] = time.time() + 10.0
        else:
            # Assinatura falsa
            fake_event["nonce"] = base_event["nonce"] + 500 + i
            fake_event["signature"] = "a" * 64

        if server.verify_event(fake_event):
            accepted_fakes += 1

    far = (accepted_fakes / total_fakes) * 100
    print(f"Total de eventos falsificados testados: {total_fakes}")
    print(f"Eventos falsificados aceitos indevidamente: {accepted_fakes}")
    print(f"Taxa de Aceitação Falsa (FAR): {far:.2f}%")

    assert far <= 5.0, f"FAR muito alta: {far}%."
    print("\n[SUCESSO] Protocolo validado com sucesso em todos os cenários rigorosos!")

if __name__ == "__main__":
    run_experiment()