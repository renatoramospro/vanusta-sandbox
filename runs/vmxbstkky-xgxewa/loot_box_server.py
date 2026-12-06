import hashlib
import json

# Simulação de banco de dados de transações concluídas
COMPLETED_TRANSACTIONS = set()

def generate_loot_box_result(transaction_id):
    """Simula a lógica de geração de recompensa (servidor decide)."""
    # Em um cenário real, a lógica de odds estaria aqui, não no cliente.
    return {"item": "Rare_Sword", "value": 100}

def process_loot_box_request(transaction_id: str, user_id: int) -> dict:
    """Processa a requisição, verificando idempotência."""
    if transaction_id in COMPLETED_TRANSACTIONS:
        # Ataque de Duplicação detectado
        return {"status": "error", "message": "Transaction already processed (Idempotency violation)", "code": 409}
    
    # 1. Processamento (Simulação de sucesso)
    result = generate_loot_box_result(transaction_id)
    
    # 2. Registro de Integridade (Simulação de registro imutável)
    COMPLETED_TRANSACTIONS.add(transaction_id)
    
    # 3. Retorno de confirmação (Não os dados brutos, mas um hash de confirmação)
    confirmation_data = json.dumps({"user": user_id, "result": result})
    transaction_hash = hashlib.sha256(confirmation_data.encode()).hexdigest()
    
    return {"status": "success", "transaction_hash": transaction_hash, "message": "Loot box processed successfully"}

# --- Testes ---
USER_ID = 123
TX_ID_UNIQUE = "tx_abc_123"
TX_ID_DUPLICATE = "tx_abc_123"

# Tentativa 1: Sucesso
print("--- Tentativa 1: Primeira execução (Sucesso esperado) ---")
result1 = process_loot_box_request(TX_ID_UNIQUE, USER_ID)
print(f"Resultado 1: {result1}")

# Tentativa 2: Ataque de Duplicação
print("\n--- Tentativa 2: Replay/Duplicação (Bloqueio esperado) ---")
result2 = process_loot_box_request(TX_ID_DUPLICATE, USER_ID)
print(f"Resultado 2: {result2}")

# Verificação de integridade
assert result1['status'] == 'success'
assert result2['status'] == 'error'
assert result2['code'] == 409
print("\nVerificação de integridade concluída: Duplicação bloqueada com código 409.")