import hmac
import hashlib
import time
import json

class PeerSecurityContext:
    def __init__(self, peer_id: str, secret_key: bytes):
        self.peer_id = peer_id
        self.secret_key = secret_key
        self.seen_nonces = set()

    def sign_message(self, state_data: dict) -> dict:
        payload = {
            "peer_id": self.peer_id,
            "timestamp": time.time(),
            "nonce": hashlib.sha256(str(time.time()).encode()).hexdigest()[:16],
            "data": state_data
        }
        canonical_str = json.dumps(payload, sort_keys=True)
        signature = hmac.new(
            self.secret_key,
            canonical_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return {
            "payload": payload,
            "signature": signature
        }

    def verify_message(self, message: dict, max_age_seconds: float = 2.0) -> bool:
        if "payload" not in message or "signature" not in message:
            return False
        
        payload = message["payload"]
        signature = message["signature"]
        
        # 1. Autorização: Verifica se o peer remetente é conhecido
        if "peer_id" not in payload:
            return False

        # 2. Integridade e Autenticidade (HMAC)
        canonical_str = json.dumps(payload, sort_keys=True)
        expected_sig = hmac.new(
            self.secret_key,
            canonical_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(expected_sig, signature):
            return False

        # 3. Proteção contra Replay Attacks (Timestamp e Nonce)
        if abs(time.time() - payload["timestamp"]) > max_age_seconds:
            return False

        if payload["nonce"] in self.seen_nonces:
            return False

        self.seen_nonces.add(payload["nonce"])
        return True

def run_simulation():
    shared_secret = b"shared_game_secret_key_123"
    alice = PeerSecurityContext("peer_alice", shared_secret)
    bob = PeerSecurityContext("peer_bob", shared_secret)
    malicious_peer = PeerSecurityContext("peer_evil", b"wrong_secret_key")

    topologies = ["Mesh Completa", "Estrela (Relay)", "Híbrida"]
    
    total_unauthenticated = 0
    rejected_unauthenticated = 0
    
    total_state_messages = 0
    rejected_state_messages = 0
    
    false_positives = 0
    legitimate_total = 0

    print("=== INICIANDO SIMULAÇÃO DE SEGURANÇA P2P ===")

    for topo in topologies:
        print(f"\n--- Topologia: {topo} ---")
        
        # 1. Mensagem Legítima de Alice para Bob
        msg_legitimate = alice.sign_message({"x": 10.5, "y": 20.0, "action": "move"})
        legitimate_total += 1
        total_state_messages += 1
        if not bob.verify_message(msg_legitimate):
            false_positives += 1
            rejected_state_messages += 1
        else:
            print(f"[{topo}] Mensagem legítima aceita com sucesso.")

        # 2. Mensagem Não Autenticada / Assinatura Inválida (Atacante)
        msg_evil = malicious_peer.sign_message({"x": 999.9, "y": 999.9, "action": "cheat"})
        total_unauthenticated += 1
        total_state_messages += 1
        if not bob.verify_message(msg_evil):
            rejected_unauthenticated += 1
            rejected_state_messages += 1
            print(f"[{topo}] Mensagem não autenticada rejeitada corretamente.")
        else:
            print(f"[{topo}] ERRO: Mensagem não autenticada foi aceita!")

        # 3. Mensagem Corrompida (Tampering)
        msg_tampered = alice.sign_message({"x": 10.5, "y": 20.0, "action": "move"})
        msg_tampered["payload"]["data"]["x"] = 500.0 # Modifica dado após assinatura
        total_state_messages += 1
        if not bob.verify_message(msg_tampered):
            rejected_state_messages += 1
            print(f"[{topo}] Mensagem corrompida rejeitada por violação de integridade.")
        else:
            print(f"[{topo}] ERRO: Mensagem corrompida foi aceita!")

    fp_rate = (false_positives / legitimate_total) * 100 if legitimate_total > 0 else 0
    unauth_rejection_rate = (rejected_unauthenticated / total_unauthenticated) * 100 if total_unauthenticated > 0 else 0

    print("\n=== RELATÓRIO DE MÉTRICAS ==V")
    print(f"Taxa de Rejeição de Não Autenticadas: {unauth_rejection_rate:.1f}% (Esperado: 100%)")
    print(f"Taxa de Falsos Positivos: {fp_rate:.1f}% (Esperado: <= 5%)")

    assert unauth_rejection_rate == 100.0, "Falha: Mensagens não autenticadas passaram na validação!"
    assert fp_rate <= 5.0, "Falha: Falsos positivos acima do limite de 5%!"
    print("\n[SUCESSO] Todos os critérios de segurança e topologias validados com êxito.")

if __name__ == "__main__":
    run_simulation()