import json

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

def validate_transaction(item_id: str, quantity: int, source: str) -> dict:
    """
    Valida uma transação econômica contra as regras de negócio do servidor.
    Retorna um status de sucesso ou falha com justificativa.
    """
    if item_id not in ITEM_DEFINITIONS:
        return {"success": False, "reason": f"Item '{item_id}' não existe no catálogo."}

    definition = ITEM_DEFINITIONS[item_id]

    # 1. Validação de Fonte Autorizada
    if source not in definition['authorized_sources']:
        return {"success": False, "reason": f"Fonte '{source}' não autorizada para '{item_id}'. Fontes válidas: {definition['authorized_sources']}"}

    # 2. Validação de Limite de Estoque (Prevenção de criação/manipulação fora das regras)
    current = CURRENT_STOCK.get(item_id, 0)
    new_stock = current + quantity

    if new_stock > definition['max_stock']:
        return {"success": False, "reason": f"Transação excede o limite de estoque. Atual: {current}, Tentativa: {quantity}, Máximo: {definition['max_stock']}"}

    # Se todas as validações passarem, a transação é considerada válida no nível de lógica de negócio
    # (A atualização real do estoque seria feita em uma transação ACID do DB, simulada aqui)
    CURRENT_STOCK[item_id] = new_stock
    return {"success": True, "new_stock": new_stock}

# --- Testes de Segurança e Regras de Negócio ---

print("--- Teste 1: Transação Válida (Gold via Quest) ---")
result_valid = validate_transaction('gold', 100, 'quest')
print(f"Resultado: {json.dumps(result_valid)}")

print("\n--- Teste 2: Violação de Fonte Não Autorizada (Sword via Shop) ---")
# Ataque de lógica: tentar obter item raro de fonte não autorizada
result_source_fail = validate_transaction('rare_sword', 1, 'shop')
print(f"Resultado: {json.dumps(result_source_fail)}")

print("\n--- Teste 3: Violação de Limite de Estoque (Gold) ---")
# Tentativa de gerar mais do que o máximo permitido (10000)
# Estoque atual após T1: 9500 + 100 = 9600. Tentativa de adicionar 5000 (9600+5000 > 10000)
result_stock_fail = validate_transaction('gold', 5000, 'quest')
print(f"Resultado: {json.dumps(result_stock_fail)}")

print("\n--- Teste 4: Transação Válida (Sword via Drop) ---")
# Teste de sucesso com item raro
result_valid_sword = validate_transaction('rare_sword', 5, 'drop')
print(f"Resultado: {json.dumps(result_valid_sword)}")

print("\n--- Verificação Final de Estoque ---")
print(f"Estoque final de Gold: {CURRENT_STOCK['gold']}")
print(f"Estoque final de Rare_Sword: {CURRENT_STOCK['rare_sword']}")