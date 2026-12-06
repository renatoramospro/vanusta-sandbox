import hmac
import hashlib
import time

class GameEventProtocol:
    def __init__(self, shared_secret: bytes):
        self.secret = shared_secret
        self.client_nonce = 0
        self.server_last_nonce = 0
        self.max_time_drift = 5.0  # segundos

    def create_event(self, action: str, data: dict) -> dict:
        self.client_nonce += 1
        timestamp = time.time()
        
        # Payload canônico para serialização determinística
        payload_str = f"nonce={self.client_nonce}&ts={timestamp}&action={action}&data={str(data)}"
        
        # Assinatura HMAC-SHA256
        signature = hmac.new(
            self.secret,
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        return {
            "nonce": self.client_nonce,
            "timestamp": timestamp,
            "action": action,
            "data": data,
            "signature": signature
        }

class GameServer:
    def __init__(self, shared_secret: bytes):
        self.secret = shared_secret
        self.last_nonce = 0
        self.max_time_drift = 5.0

    def verify_event(self, event: dict) -> bool:
        # 1. Validação de Nonce (Anti-Replay rigoroso)
        if event["nonce"] <= self.last_nonce:
            return False  # Replay ou pacote fora de ordem detectado
        
        # 2. Validação de Timestamp (Janela de tempo)
        current_time = time.time()
        if abs(current_time - event["timestamp"]) > self.max_time_drift:
            return False  # Evento expirado ou relógio adulterado

        # 3. Recriação do payload canônico para verificação da assinatura
        payload_str = f"nonce={event['nonce']}&ts={event['timestamp']}&action={event['action']}&data={str(event['data'])}"
        
        expected_signature = hmac.new(
            self.secret,
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        # 4. Comparação segura contra timing attacks
        if not hmac.compare_digest(expected_signature, event["signature"]):
            return False  # Modificação de dados detectada

        # Atualiza o estado do servidor
        self.last_nonce = event["nonce"]
        return True

def run_experiment():
    secret = b"chave_secreta_super_segura_do_jogo"
    protocol = GameEventProtocol(secret)
    server = GameServer(secret)

    print("--- INICIANDO TESTE 1: 100 Eventos Consecutivos Legítimos ---")
    legit_success_count = 0
    for i in range(100):
        event = protocol.create_event("move", {"x": i, "y": i * 2})
        if server.verify_event(event):
            legit_success_count += 1

    print(f"Eventos legítimos validados com sucesso: {legit_success_count}/100")
    assert legit_success_count == 100, "Falha na validação de eventos legítimos consecutivos!"

    print("\n--- INICIANDO TESTE 2: Simulação de Ataques (1000 Eventos) ---")
    # Tipos de ataques:
    # 1. Replay de eventos já enviados
    # 2. Modificação de payload (tampering) sem alterar a assinatura
    # 3. Injeção de nonces antigos ou inválidos

    accepted_fakes = 0
    total_fakes = 1000

    # Geramos um evento base legítimo para reutilizar nos ataques de replay
    base_event = protocol.create_event("attack", {"target": "boss"})
    
    for i in range(total_fakes):
        # Criamos cópias para simular diferentes vetores de ataque
        fake_event = base_event.copy()
        
        if i % 3 == 0:
            # Ataque de Replay puro (mesmo nonce e assinatura)
            pass
        elif i % 3 == 1:
            # Ataque de Modificação de Payload (muda os dados mas mantém assinatura antiga)
            fake_event["data"] = {"target": f"player_cheater_{i}"}
        else:
            # Ataque com Nonce aleatório/forjado e assinatura inválida
            fake_event["nonce"] = base_event["nonce"] + 1000 + i
            fake_event["signature"] = "assinatura_falsa_invalida"

        if server.verify_event(fake_event):
            accepted_fakes += 1

    far = (accepted_fakes / total_fakes) * 100
    print(f"Total de eventos falsificados testados: {total_fakes}")
    print(f"Eventos falsificados aceitos indevidamente: {accepted_fakes}")
    print(f"Taxa de Aceitação Falsa (FAR): {far:.2f}%")

    # O critério exige reduzir a taxa de aceitação para <= 5% (ou seja, FAR <= 5%)
    assert far <= 5.0, f"FAR muito alta: {far}%. O protocolo falhou na mitigação de ataques!"
    print("\n[SUCESSO] O protocolo atendeu rigorosamente a todos os critérios de sucesso!")

if __name__ == "__main__":
    run_experiment()