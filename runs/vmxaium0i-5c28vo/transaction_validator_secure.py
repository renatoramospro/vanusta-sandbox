import json
import time
from collections import defaultdict
import threading

# --- Modelo de Dados e Regras de Negócio (Simulação) ---
ITEM_DEFINITIONS = {
    'gold': {'max_stock': 10000, 'authorized_sources': ['quest', 'shop']},
    'rare_sword': {'max_stock': 50, 'authorized_sources': ['drop', 'craft']}
}

# Estado simulado do estoque no servidor
CURRENT_STOCK = {
    'gold': 9500,
    'rare_sword': 45
}

# Mecanismos de Segurança e Auditoria
TRANSACTION_NONCES = {}  # {user_id: {nonce: timestamp}}
STOCK_LOCK = threading.Lock() # Simulação de lock de DB para atomicidade
AUDIT_LOG = []
METRICS = defaultdict(int)

def log_audit(transaction_data: dict, status: str):
    """Registra a tentativa de transação."""
    AUDIT_LOG.append({
        "timestamp": time.time(),
        "status": status,
        "data": transaction_data
    })
    METRICS[status] += 1

def validate_transaction_secure(user_id: str, item_id: str, quantity: int, source: str, nonce: str) -> dict:
    """
    Valida uma transação econômica com proteção contra replay, atomicidade e auditoria.
    """
    # 1. Proteção contra Replay (Nonce Check)
    if user_id not in TRANSACTION_NONCES:
        TRANSACTION_NONCES[user_id] = {}
    if nonce in TRANSACTION_NONCES[user_id]:
        log_audit({"user_id": user_id, "item_id": item_id, "quantity": quantity, "source": source, "nonce": nonce}, "REPLAY_DETECTED")
        return {"success": False, "reason": "Nonce já utilizado. Ataque de Replay detectado."}

    # 2. Validações de Negócio (Fonte e Estoque)
    if item_id not in ITEM_DEFINITIONS:
        log_audit({"user_id": user_id, "item_id": item_id, "quantity": quantity, "source": source, "nonce": nonce}, "ITEM_NOT_FOUND")
        return {"success": False, "reason": f"Item '{item_id}' não existe no catálogo."}

    definition = ITEM_DEFINITIONS[item_id]
    if source not in definition['authorized_sources']:
        log_audit({"user_id": user_id, "item_id": item_id, "quantity": quantity, "source": source, "nonce": nonce}, "SOURCE_UNAUTHORIZED")
        return {"success": False, "reason": f"Fonte '{source}' não autorizada para '{item_id}'."}

    # 3. Atomicidade (Simulação de Transação DB)
    with STOCK_LOCK:
        current = CURRENT_STOCK.get(item_id, 0)
        new_stock = current + quantity

        if new_stock > definition['max_stock']:
            log_audit({"user_id": user_id, "item_id": item_id, "quantity": quantity, "source": source, "nonce": nonce}, "STOCK_EXCEEDED")
            return {"success": False, "reason": f"Transação excede o limite de estoque. Máximo: {definition['max_stock']}"}

        # Se tudo OK, atualiza o estado e registra o nonce
        CURRENT_STOCK[item_id] = new_stock
        TRANSACTION_NONCES[user_id][nonce] = time.time()
        log_audit({"user_id": user_id, "item_id": item_id, "quantity": quantity, "source": source, "nonce": nonce}, "SUCCESS")
        return {"success": True, "new_stock": new_stock}

# --- Testes de Segurança e Regras de Negócio ---

USER_A = "user_123"
NONCE_VALID = "abc123xyz"
NONCE_REPLAY = "abc123xyz" # Mesmo nonce
NONCE_NEW = "def456uvw"

print("--- Teste 1: Transação Válida (Gold via Quest) ---")
result_valid = validate_transaction_secure(USER_A, 'gold', 100, 'quest', NONCE_VALID)
print(f"Resultado: {json.dumps(result_valid)}")

print("\n--- Teste 2: Violação de Fonte Não Autorizada (Sword via Shop) ---")
result_source_fail = validate_transaction_secure(USER_A, 'rare_sword', 1, 'shop', NONCE_NEW)
print(f"Resultado: {json.dumps(result_source_fail)}")

print("\n--- Teste 3: Violação de Limite de Estoque (Gold) ---")
# Estoque após T1: 9600. Tentativa de adicionar 5000 (9600+5000 > 10000)
result_stock_fail = validate_transaction_secure(USER_A, 'gold', 5000, 'quest', NONCE_NEW)
print(f"Resultado: {json.dumps(result_stock_fail)}")

print("\n--- Teste 4: Ataque de Replay (Usando Nonce de T1) ---")
# Tenta usar o NONCE_VALID novamente
result_replay_fail = validate_transaction_secure(USER_A, 'gold', 10, 'quest', NONCE_VALID)
print(f"Resultado: {json.dumps(result_replay_fail)}")

print("\n--- Teste 5: Transação Válida (Sword via Drop) ---")
# Usando um novo nonce
result_valid_sword = validate_transaction_secure(USER_A, 'rare_sword', 5, 'drop', NONCE_NEW)
print(f"Resultado: {json.dumps(result_valid_sword)}")


print("\n--- Verificação Final de Estoque e Métricas ---")
print(f"Estoque final de Gold: {CURRENT_STOCK['gold']}")
print(f"Estoque final de Rare_Sword: {CURRENT_STOCK['rare_sword']}")
print(f"Métricas de Transação: {dict(METRICS)}")
print(f"Total de Logs de Auditoria: {len(AUDIT_LOG)}")