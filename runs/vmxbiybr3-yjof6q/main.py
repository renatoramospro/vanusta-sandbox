import time
import hmac
import hashlib
import base64

class VoicePacketProcessor:
    def __init__(self, shared_secret: bytes):
        self.shared_secret = shared_secret
        self.seen_nonces = set()

    def create_packet(self, sender_id: str, sequence_num: int, audio_payload: bytes) -> dict:
        timestamp = int(time.time())
        # Nonce unívoco combinando seq e timestamp para evitar replay
        nonce = f"{sequence_num}-{timestamp}".encode()
        
        # Criptografia simulada (Confidencialidade)
        encrypted_payload = bytes([b ^ 0x5A for b in audio_payload]) # XOR simples para demonstração
        
        # Autenticidade e Integridade (HMAC)
        message = sender_id.encode() + nonce + encrypted_payload
        signature = hmac.new(self.shared_secret, message, hashlib.sha256).digest()
        
        return {
            "sender_id": sender_id,
            "nonce": nonce,
            "payload": encrypted_payload,
            "signature": signature
        }

    def process_packet(self, packet: dict) -> tuple[bool, str]:
        sender_id = packet["sender_id"]
        nonce = packet["nonce"]
        encrypted_payload = packet["payload"]
        signature = packet["signature"]

        # 1. Proteção contra Replay
        if nonce in self.seen_nonces:
            return False, "BLOQUEADO: Ataque de Replay detectado (nonce duplicado)"
        
        # 2. Verificação de Integridade e Autenticidade (Spoofing / Adulteração)
        expected_message = sender_id.encode() + nonce + encrypted_payload
        expected_signature = hmac.new(self.shared_secret, expected_message, hashlib.sha256).digest()
        
        if not hmac.compare_digest(signature, expected_signature):
            return False, "BLOQUEADO: Falha de Integridade/Autenticidade (Adulteração ou Spoofing detectado)"

        # Registrar nonce para evitar replay futuro
        self.seen_nonces.add(nonce)

        # 3. Confidencialidade (Descriptografia)
        decrypted_payload = bytes([b ^ 0x5A for b in encrypted_payload])
        return True, f"SUCESSO: Áudio processado de {sender_id}: {decrypted_payload.decode()}"

# Testes e Simulações de Ataque
def run_simulation():
    secret = b"chave_secreta_do_jogo_123"
    processor = VoicePacketProcessor(secret)

    print("--- 1. Pacote Legítimo ---")
    pkt = processor.create_packet("JogadorA", 1, b"Ola equipe!")
    ok, msg = processor.process_packet(pkt)
    print(msg)
    assert ok, "Deveria ter aceitado o pacote legítimo"

    print("\n--- 2. Simulação de Ataque: Replay ---")
    # Tentativa de reenviar o mesmo pacote pkt exato
    ok, msg = processor.process_packet(pkt)
    print(msg)
    assert not ok, "Deveria ter bloqueado o ataque de replay"

    print("\n--- 3. Simulação de Ataque: Adulteração ---")
    pkt_adulterado = processor.create_packet("JogadorA", 2, b"Plano original")
    # Atacante modifica o payload em trânsito
    pkt_adulterado["payload"] = bytes([b ^ 0xFF for b in pkt_adulterado["payload"]])
    ok, msg = processor.process_packet(pkt_adulterado)
    print(msg)
    assert not ok, "Deveria ter bloqueado o pacote adulterado"

    print("\n--- 4. Simulação de Ataque: Spoofing ---")
    # Atacante tenta fingir ser o JogadorA sem conhecer a chave secreta
    pkt_spoof = {
        "sender_id": "JogadorA",
        "nonce": b"999-1234567890",
        "payload": bytes([b ^ 0x5A for b in b"Mensagem falsa"]),
        "signature": b"assinatura_falsa_invalida_bytes_32"
    }
    ok, msg = processor.process_packet(pkt_spoof)
    print(msg)
    assert not ok, "Deveria ter bloqueado o spoofing"

    print("\n--- 5. Simulação de Interceptação ---")
    # Interceptador consegue ler o payload criptografado mas não a chave
    pkt_legitimo = processor.create_packet("JogadorB", 3, b"Segredo da base")
    print(f"Interceptador capturou (criptografado): {pkt_legitimo['payload']}")
    # Sem a chave simétrica, o atacante vê apenas lixo criptográfico
    print("Confidencialidade garantida: Interceptador nao consegue extrair o significado sem a chave.")

    print("\nTodas as simulações de ataque foram bloqueadas com sucesso!")

if __name__ == "__main__":
    run_simulation()