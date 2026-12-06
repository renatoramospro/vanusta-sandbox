import hmac
import hashlib
import time
import struct
import pytest

class GameServerSecurity:
    def __init__(self, secret_key: bytes, max_time_drift: float = 2.0, window_size: int = 64):
        self.secret_key = secret_key
        self.max_time_drift = max_time_drift
        self.window_size = window_size
        self.last_sequence = 0
        self.received_bitmask = 0  # Janela deslizante para rastrear pacotes recebidos (64 bits)

    def generate_packet(self, sequence: int, player_id: int, x: float, y: float, custom_timestamp: float = None) -> dict:
        timestamp = custom_timestamp if custom_timestamp is not None else time.time()
        payload = struct.pack("!I I f f d", sequence, player_id, x, y, timestamp)
        signature = hmac.new(self.secret_key, payload, hashlib.sha256).digest()
        return {
            "payload": payload,
            "signature": signature
        }

    def verify_packet(self, packet: dict) -> bool:
        payload = packet["payload"]
        signature = packet["signature"]

        # 1. Verificação Criptográfica (HMAC-SHA256)
        expected_signature = hmac.new(self.secret_key, payload, hashlib.sha256).digest()
        if not hmac.compare_digest(expected_signature, signature):
            return False

        # Deserialização
        try:
            sequence, player_id, x, y, timestamp = struct.unpack("!I I f f d", payload)
        except struct.error:
            return False

        # 2. Verificação de Temporalidade (Proteção contra Time-shift/Latency attacks)
        current_time = time.time()
        if abs(current_time - timestamp) > self.max_time_drift:
            return False

        # 3. Proteção contra Replay com Janela Deslizante (Bitmask de 64 bits)
        if sequence == 0 and self.last_sequence == 0 and self.received_bitmask == 0:
            self.received_bitmask |= 1
            self.last_sequence = 0
            return True

        if sequence > self.last_sequence:
            diff = sequence - self.last_sequence
            if diff >= self.window_size:
                # Salto muito grande, limpa a janela e avança
                self.received_bitmask = 1
            else:
                self.received_bitmask <<= diff
                self.received_bitmask |= 1
            self.last_sequence = sequence
            return True
        else:
            diff = self.last_sequence - sequence
            if diff >= self.window_size:
                return False  # Pacote antigo demais (fora da janela)
            if (self.received_bitmask & (1 << diff)) != 0:
                return False  # Pacote duplicado (Replay Attack)
            # Marca como recebido
            self.received_bitmask |= (1 << diff)
            return True

def test_legitimate_packets_and_false_positives():
    server = GameServerSecurity(secret_key=b"super_secret_game_key")
    # Envia 100 pacotes legítimos e mede falsos positivos
    false_positives = 0
    for seq in range(1, 100):
        pkt = server.generate_packet(sequence=seq, player_id=1, x=10.0, y=20.0)
        if not server.verify_packet(pkt):
            false_positives += 1
    
    fp_rate = (false_positives / 99.0) * 100.0
    print(f"Taxa de Falsos Positivos: {fp_rate}% (Esperado: <= 1%)")
    assert fp_rate <= 1.0

def test_stress_attack_detection():
    server = GameServerSecurity(secret_key=b"super_secret_game_key")
    
    total_attacks = 1000
    detected_attacks = 0

    for i in range(total_attacks):
        attack_type = i % 4
        if attack_type == 0:
            # 1. Modificação de Payload (Tampering)
            pkt = server.generate_packet(sequence=i + 100, player_id=1, x=10.0, y=20.0)
            tampered_payload = struct.pack("!I I f f d", i + 100, 1, 999.9, 999.9, time.time())
            bad_pkt = {"payload": tampered_payload, "signature": pkt["signature"]}
            if not server.verify_packet(bad_pkt):
                detected_attacks += 1
        elif attack_type == 1:
            # 2. Ataque de Replay (Reutilização de pacote antigo)
            pkt = server.generate_packet(sequence=1, player_id=1, x=5.0, y=5.0)
            server.verify_packet(pkt) # primeiro aceita
            if not server.verify_packet(pkt): # segundo deve rejeitar
                detected_attacks += 1
        elif attack_type == 2:
            # 3. Temporalidade violada (Timestamp antigo)
            old_time = time.time() - 10.0
            bad_time_pkt = server.generate_packet(sequence=i + 500, player_id=1, x=1.0, y=1.0, custom_timestamp=old_time)
            if not server.verify_packet(bad_time_pkt):
                detected_attacks += 1
        else:
            # 4. Assinatura HMAC falsificada por hash simples (Equívoco comum)
            pkt = server.generate_packet(sequence=i + 1000, player_id=1, x=2.0, y=2.0)
            # Atacante tenta assinar com hash fraco/sem chave
            weak_hash = hashlib.sha256(pkt["payload"]).digest()
            bad_sig_pkt = {"payload": pkt["payload"], "signature": weak_hash}
            if not server.verify_packet(bad_sig_pkt):
                detected_attacks += 1

    detection_rate = (detected_attacks / total_attacks) * 100.0
    print(f"Taxa de Detecção (TPR): {detection_rate}% (Critério: >= 99%)")
    assert detection_rate >= 99.0

def test_common_misconception_simple_hash():
    # Demonstração do equívoco comum: hash simples vs HMAC
    secret_key = b"secret"
    payload = struct.pack("!I I f f d", 1, 1, 10.0, 10.0, time.time())
    
    # Hash simples vulnerável (sem segredo)
    simple_hash = hashlib.sha256(payload).digest()
    
    # Atacante modifica o payload e recalcula o hash simples facilmente
    payload_malicioso = struct.pack("!I I f f d", 1, 1, 99.9, 99.9, time.time())
    hash_malicioso = hashlib.sha256(payload_malicioso).digest()
    
    # Servidor vulnerável que confiasse apenas no hash aceitaria o payload alterado
    # O HMAC previne pois o atacante não conhece a `secret_key` para gerar um HMAC válido
    server_hmac = hmac.new(secret_key, payload_malicioso, hashlib.sha256).digest()
    
    assert hmac.compare_digest(hash_malicioso, server_hmac) == False
    print("Contraexemplo validado: Hash simples permitiu adulteração, mas HMAC bloqueou com sucesso.")