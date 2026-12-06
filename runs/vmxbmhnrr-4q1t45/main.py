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
            "type": "GAME_STATE",
            "payload": payload,
            "signature": signature
        }

    def verify_message(self, message: dict, max_age_seconds: float = 2.0) -> bool:
        msg_type = message.get("type")

        # 1. Diferenciação de Infraestrutura vs Estado Crítico
        if msg_type in ["DISCOVERY", "KEEP_ALIVE"]:
            # Mensagens de infraestrutura são permitidas sem HMAC de estado de jogo
            return True

        if msg_type != "GAME_STATE":
            return False

        if "payload" not in message or "signature" not in message:
            return False
        
        payload = message["payload"]
        signature = message["signature"]
        
        if "peer_id" not in payload:
            return False

        # Integridade e Autenticidade (HMAC)
        canonical_str = json.dumps(payload, sort_keys=True)
        expected_sig = hmac.new(
            self.secret_key,
            canonical_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(expected_sig, signature):
            return False

        # Proteção contra Replay Attacks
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

    topologies = ["Mesh Completa", "Estrela (Relay)", "Híbrida"]
    
    total_unauthenticated_state = 0
    rejected_unauthenticated_state = 0
    
    legitimate_total = 0
    false_positives = 0

    print("=== INICIANDO SIMULAÇÃO P2P (COM DIFERENCIAÇÃO DE INFRAESTRUTURA) ===")

    for topo in topologies:
        print(f"\n--- Topologia: {topo} ---")

        # 1. Teste de Infraestrutura (Keep-Alive / Descoberta sem HMAC) - Deve ser aceito
        infra_msg = {"type": "KEEP_ALIVE", "peer_id": "peer_charlie"}
        if bob.verify_message(infra_msg):
            print(f"[{topo}] Mensagem de infraestrutura (Keep-Alive) aceita corretamente sem HMAC.")
        else:
            print(f"[{topo}] ERRO: Mensagem de infraestrutura rejeitada indevidamente!")
            false_positives += 1

        # 2. Mensagem Legítima de Estado de Jogo
        legitimate_msg = alice.sign_message({"x": 10.5, "y": 20.0, "action": "MOVE"})
        legitimate_total += 1
        if bob.verify_message(legitimate_msg):
            print(f"[{topo}] Mensagem de estado legítima aceita com sucesso.")
        else:
            false_positives += 1

        # 3. Mensagem de Estado Não Autenticada (Sem assinatura/HMAC) - Deve ser estritamente rejeitada
        total_unauthenticated_state += 1
        unauth_msg = {
            "type": "GAME_STATE",
            "payload": {"peer_id": "peer_mallory", "timestamp": time.time(), "nonce": "abc", "data": {"x": 99, "y": 99}}
        }
        if not bob.verify_message(unauth_msg):
            rejected_unauthenticated_state += 1
            print(f"[{topo}] Mensagem de estado não autenticada rejeitada corretamente.")
        else:
            print(f"[{topo}] FALHA: Mensagem de estado não autenticada passou!")

        # 4. Mensagem de Estado Corrompida (Tampering) - Deve ser rejeitada
        total_unauthenticated_state += 1
        corrupt_msg = alice.sign_message({"x": 10.5, "y": 20.0, "action": "MOVE"})
        corrupt_msg["payload"]["data"]["x"] = 999.9  # Modifica o dado após assinar
        if not bob.verify_message(corrupt_msg):
            rejected_unauthenticated_state += 1
            print(f"[{topo}] Mensagem de estado corrompida rejeitada por violação de integridade.")
        else:
            print(f"[{topo}] FALHA: Mensagem corrompida passou!")

    fp_rate = (false_positives / legitimate_total) * 100 if legitimate_total > 0 else 0
    unauth_rejection_rate = (rejected_unauthenticated_state / total_unauthenticated_state) * 100 if total_unauthenticated_state > 0 else 0

    print("\n=== RELATÓRIO DE MÉTRICAS ===")
    print(f"Taxa de Rejeição de Estado Não Autenticado/Corrompido: {unauth_rejection_rate:.1f}% (Esperado: 100%)")
    print(f"Taxa de Falsos Positivos (incluindo infraestrutura): {fp_rate:.1f}% (Esperado: <= 5%)")

    assert unauth_rejection_rate == 100.0, "Falha: Mensagens de estado não autenticadas/corrompidas passaram!"
    assert fp_rate <= 5.0, "Falha: Falsos positivos acima do limite de 5%!"
    print("\n[SUCESSO] Contratos de segurança validados com distinção entre infraestrutura e estado crítico.")

if __name__ == "__main__":
    run_simulation()