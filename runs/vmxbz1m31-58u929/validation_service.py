import hmac
import hashlib
import json
import time
import uuid
from typing import Dict, Any, Tuple

# --- Configurações de Simulação ---
SECRET_KEY = b"super_secret_key_for_hmac"
MAX_SCORE = 10000
MIN_SCORE = 1
# Simulação de banco de dados de submissões já vistas (para prevenir Replay)
PROCESSED_SUBMISSIONS = set()

def generate_signature(payload_data: str) -> str:
    """Gera a assinatura HMAC-SHA256 para o payload."""
    return hmac.new(SECRET_KEY, payload_data.encode('utf-8'), hashlib.sha256).hexdigest()

def validate_submission(payload: Dict[str, Any], signature_received: str) -> Tuple[bool, str]:
    """
    Valida o payload: 1. Assinatura, 2. Limites, 3. Replay.
    Retorna (is_valid, reason_or_success_message)
    """
    # 1. Verificação de Assinatura (Integridade e Autenticidade)
    # O payload para assinatura deve ser consistente (excluindo a própria assinatura)
    payload_to_sign = json.dumps({k: v for k, v in payload.items() if k != 'signature'}, sort_keys=True)
    expected_signature = generate_signature(payload_to_sign)

    if not hmac.compare_digest(expected_signature, signature_received):
        return False, "SIGNATURE_MISMATCH"

    # 2. Verificação de Limites Plausíveis
    score = payload.get('score', 0)
    if not (MIN_SCORE <= score <= MAX_SCORE):
        return False, f"SCORE_OUT_OF_BOUNDS ({MIN_SCORE}-{MAX_SCORE})"

    # 3. Prevenção de Replay (Unicidade)
    submission_id = payload.get('submission_id')
    if not submission_id:
        return False, "MISSING_SUBMISSION_ID"
        
    if submission_id in PROCESSED_SUBMISSIONS:
        return False, "REPLAY_ATTACK_DETECTED"

    # Se passou em todas as validações:
    PROCESSED_SUBMISSIONS.add(submission_id)
    return True, "ACCEPTED"

def generate_audit_log(payload: Dict[str, Any], status: str, reason: str) -> Dict[str, Any]:
    """Gera o registro auditável no formato especificado."""
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "session_id": payload.get('session_id', 'UNKNOWN'),
        "player_id": payload.get('player_id', 'UNKNOWN'),
        "score_submitted": payload.get('score', 0),
        "validation_status": status,
        "reason": reason,
        "ip_address": payload.get('ip_address', '0.0.0.0')
    }

# --- Testes ---

# 1. Submissão Legítima
legit_payload = {
    "session_id": str(uuid.uuid4()),
    "player_id": "player_123",
    "score": 5500,
    "submission_id": str(uuid.uuid4()),
    "ip_address": "192.168.1.1"
}
legit_payload_str = json.dumps(legit_payload, sort_keys=True)
legit_signature = generate_signature(legit_payload_str)
legit_payload['signature'] = legit_signature

# 2. Fraude: Score Fora de Limite (Score Manipulation)
fraud_score_payload = legit_payload.copy()
fraud_score_payload['score'] = 20000 # > MAX_SCORE
fraud_score_payload_str = json.dumps(fraud_score_payload, sort_keys=True)
fraud_score_signature = generate_signature(fraud_score_payload_str)
fraud_score_payload['signature'] = fraud_score_signature

# 3. Fraude: Replay Attack (Usando o ID da submissão legítima)
replay_payload = legit_payload.copy()
# Mantém o mesmo submission_id do legítimo
replay_payload['submission_id'] = legit_payload['submission_id'] 
replay_payload_str = json.dumps(replay_payload, sort_keys=True)
replay_signature = generate_signature(replay_payload_str)
replay_payload['signature'] = replay_signature

# 4. Fraude: Assinatura Inválida (Spoofing/Tampering)
tamper_payload = legit_payload.copy()
tamper_payload['score'] = 1 # Score válido, mas assinatura será forçada a ser errada
tamper_payload_str = json.dumps(tamper_payload, sort_keys=True)
# Usamos uma chave errada para forçar falha de HMAC
tamper_signature = hmac.new(b"wrong_key", tamper_payload_str.encode('utf-8'), hashlib.sha256).hexdigest()
tamper_payload['signature'] = tamper_signature


print("--- Teste 1: Submissão Legítima ---")
valid, reason = validate_submission(legit_payload, legit_payload['signature'])
print(f"Resultado: {valid}, Motivo: {reason}")
if valid:
    log = generate_audit_log(legit_payload, "ACCEPTED", "Score within bounds")
    print(f"Log Auditável (Aceito): {json.dumps(log)}")

print("\n--- Teste 2: Fraude - Score Fora de Limite ---")
valid, reason = validate_submission(fraud_score_payload, fraud_score_payload['signature'])
print(f"Resultado: {valid}, Motivo: {reason}")
if not valid:
    log = generate_audit_log(fraud_score_payload, "REJECTED", reason)
    print(f"Log Auditável (Rejeitado): {json.dumps(log)}")

print("\n--- Teste 3: Fraude - Replay Attack ---")
# Nota: O Teste 3 só funcionará se o Teste 1 foi bem-sucedido e adicionou o ID ao set.
valid, reason = validate_submission(replay_payload, replay_payload['signature'])
print(f"Resultado: {valid}, Motivo: {reason}")
if not valid:
    log = generate_audit_log(replay_payload, "REJECTED", reason)
    print(f"Log Auditável (Rejeitado): {json.dumps(log)}")

print("\n--- Teste 4: Fraude - Assinatura Inválida ---")
valid, reason = validate_submission(tamper_payload, tamper_payload['signature'])
print(f"Resultado: {valid}, Motivo: {reason}")
if not valid:
    log = generate_audit_log(tamper_payload, "REJECTED", reason)
    print(f"Log Auditável (Rejeitado): {json.dumps(log)}")