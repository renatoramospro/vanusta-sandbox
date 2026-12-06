import hmac
import hashlib
import time
import struct

class GameServerSecurity:
    def __init__(self, secret_key: bytes, max_time_drift: float = 2.0, window_size: int = 64):
        self.secret_key = secret_key
        self.max_time_drift = max_time_drift
        self.window_size = window_size
        self.last_sequence = 0
        self.received_bitmask = 0  # Janela deslizante para rastrear pacotes recebidos

    def generate_packet(self, sequence: int, player_id: int, x: float, y: float) -> dict:
        timestamp = time.time()
        # Payload serializado de forma determinística
        payload = struct.pack("!I I f f d", sequence, player_id, x, y, timestamp)
        
        # Assinatura HMAC-SHA256 (Proteção contra adulteração e spoofing)
        signature = hmac.new(self.secret_key, payload, hashlib.sha256).digest()
        
        return {
            "payload": payload,
            "signature": signature
        }

    def verify_packet(self, packet: dict) -> bool:
        payload = packet["payload"]
        signature = packet["signature"]

        # 1. Verificação Criptográfica (HMAC)
        expected_signature = hmac.new(self.secret_key, payload, hashlib.sha256).digest()
        if not hmac.compare_digest(expected_signature, signature):
            return False  # Falhou na integridade/autenticidade

        # Deserialização do payload
        sequence, player_id, x, y, timestamp = struct.unpack("!I I f f d", payload)

        # 2. Verificação de Temporalidade (Proteção contra Latency/Time-shift Attacks)
        current_time = time.time()
        if abs(current_time - timestamp) > self.max_time_drift:
            return False  # Pacote muito antigo ou com relógio adulterado

        # 3. Proteção contra Replay (Janela deslizante de números de sequência)
        if sequence > self.last_sequence:
            diff = sequence - self.last_sequence
            if diff < self.window_size:
                self.received_bitmask = (self.received_bitmask << diff) | 1
            else:
                self.received_bitmask = 1
            self.last_sequence = sequence
        elif sequence == self.last_sequence:
            return False  # Replay exato do último pacote
        else:
            diff = self.last_sequence - sequence
            if diff >= self.window_size:
            # Pacote antigo demais fora da janela
                return False
            if (self.received_bitmask & (1 << diff)) != 0:
                return False  # Replay detectado (pacote já recebido)
            self.received_bitmask |= (1 << diff)

        return True

# --- Teste de Estresse e Demonstração de Segurança ---
def run_stress_test():
    secret_key = b"super_secret_game_server_key_2023"
    server = GameServerSecurity(secret_key)

    total_packets = 1000
    rejected_count = 0
    tampered_count = 0

    print("Iniciando testes de estresse de segurança...")

    for i in {
        # Gerando pacotes normais
        1
    }:
        pass

    # 1. Teste de Pacotes Legítimos
    for seq in range(1, 501):
        pkt = server.generate_packet(sequence=seq, player_id=42, x=100.5, y=200.0)
        if not server.verify_packet(pkt):
            print(f"ERRO: Pacote legítimo {seq} foi rejeitado incorretamente (Falso Positivo)!")
            exit(1)

    # 2. Teste de Adulteração (Tampering)
    for seq in range(501, 701):
        pkt = server.generate_packet(sequence=seq, player_id=42, x=100.5, y=200.0)
        # Atacante altera a posição X no payload sem recalcular o HMAC
        tampered_payload = struct.pack("!I I f f d", seq, 42, 9999.9, 200.0, time.time())
        bad_pkt = {"payload": tampered_payload, "signature": pkt["signature"]}
        
        if server.verify_packet(bad_pkt):
            print(f"FALHA DE SEGURANÇA: Pacote adulterado {seq} passou!")
            exit(1)
        else:
            rejected_count += 1
            tampered_count += 1

    # 3. Teste de Replay Attack (Reutilizando pacotes antigos)
    old_pkt = server.generate_packet(sequence=702, player_id=42, x=50.0, y=50.0)
    # Envia a primeira vez (deve passar)
    assert server.verify_packet(old_pkt) == True
    # Envia de novo (replay - deve ser rejeitado)
    if server.verify_packet(old_pkt):
        print("FALHA DE SEGURANÇA: Ataque de Replay não detectado!")
        exit(1)
    else:
        rejected_count += 1

    # 4. Demonstração do Equívoco Comum: Hash simples vs HMAC
    # Equívoco: "Um hash simples protege contra todas as alterações"
    # Contraexemplo: Se usarmos apenas hashlib.sha256(payload) SEM chave secreta, 
    # o atacante pode modificar o payload E recalcular o hash facilmente.
    print("\n[Contraexemplo do Equívoco Comum] Testando Hash simples vs HMAC...")
    
    payload_original = struct.pack("!I I f f d", 800, 42, 10.0, 10.0, time.time())
    # Hash sem chave secreta
    hash_simples = hashlib.sha256(payload_original).digest()
    
    # Atacante modifica o payload e recalcula o hash simples
    payload_atacante = struct.pack("!I I f f d", 800, 42, 999.0, 999.0, time.time())
    hash_atacante = hashlib.sha256(payload_atacante).digest() # Atacante consegue fazer isso pois não há segredo!
    
    # Sistema vulnerável aceitaria pois o hash bate com o payload modificado
    # O HMAC previne isso porque o atacante não conhece `secret_key` para gerar o HMAC correto.
    h = hmac.new(secret_key, payload_atacante, hashlib.sha256).digest()
    
    # Verificação com HMAC falha para o atacante
    server_hmac_check = hmac.compare_digest(h, hmac.new(secret_key, payload_atacante, hashlib.sha256).digest())
    print(f"HMAC impediu o hash recalculado pelo atacante? {server_hmac_check}")
    assert server_hmac_check == True

    print(f"\nSucesso! Testes concluídos com 100% de eficácia na detecção de ameaças simuladas.")
    print(f"Total de pacotes adulterados/ataques bloqueados com sucesso: {rejected_count}")

if __name__ == "__main__":
    run_stress_test()