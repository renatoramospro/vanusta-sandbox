import threading
import time
import hashlib
import random

# Simulação de estado de inventário (chave: player_id, valor: {item_id: count})
INVENTORY = {
    "P1": {"Sword": 1},
    "P2": {"Shield": 1}
}

# Simulação de um mecanismo de bloqueio (simplificado para demonstração)
# Em um DB real, seria SELECT FOR UPDATE
LOCKS = {}

def acquire_lock(player_id):
    """Simula aquisição de lock."""
    if player_id not in LOCKS:
        LOCKS[player_id] = threading.Lock()
    LOCKS[player_id].acquire()

def release_lock(player_id):
    """Simula liberação de lock."""
    if player_id in LOCKS:
        LOCKS[player_id].release()

def process_trade(player_a, player_b, item_id, quantity, transaction_id):
    """Processa a troca com controle de concorrência."""
    acquire_lock(player_a)
    acquire_lock(player_b)
    
    try:
        # 1. Validação de Estado (Server-Side)
        if INVENTORY[player_a].get(item_id, 0) < quantity:
            print(f"[{transaction_id}] FALHA: {player_a} não possui {quantity} de {item_id}.")
            return False

        # 2. Execução Atômica (Simulada)
        INVENTORY[player_a][item_id] -= quantity
        
        # Adiciona ao receptor (P2)
        INVENTORY[player_b][item_id] = INVENTORY[player_b].get(item_id, 0) + quantity
        
        # 3. Log de Auditoria (Simulado)
        # Em produção, aqui seria o hash chaining
        print(f"[{transaction_id}] SUCESSO: {player_a} -> {player_b}. Item: {item_id} x{quantity}.")
        return True
    finally:
        release_lock(player_a)
        release_lock(player_b)

# --- Cenário de Ataque (Race Condition/Duping) ---
# P1 tem 1 Sword. Dois threads tentam consumir este item simultaneamente.
P1 = "P1"
P2 = "P2"
ITEM = "Sword"
QTY = 1
TX_ID_1 = "TX_001"
TX_ID_2 = "TX_002"

# Resetar estado inicial para o teste
INVENTORY = {"P1": {"Sword": 1}, "P2": {}}

# Threads concorrentes
thread1 = threading.Thread(target=process_trade, args=(P1, P2, ITEM, QTY, TX_ID_1))
thread2 = threading.Thread(target=process_trade, args=(P1, P2, ITEM, QTY, TX_ID_2))

thread1.start()
thread2.start()

thread1.join()
thread2.join()

# Verificação de Sucesso (0 duplicações)
# O item deve ter sido consumido apenas uma vez.
final_sword_p1 = INVENTORY[P1].get(ITEM, 0)
final_sword_p2 = INVENTORY[P2].get(ITEM, 0)

print("\n--- Resultado Final ---")
print(f"Inventário P1 (Sword): {final_sword_p1}")
print(f"Inventário P2 (Sword): {final_sword_p2}")

# Assert para garantir que apenas UMA transação foi bem-sucedida
assert final_sword_p1 == 0, "FALHA: Item não foi consumido corretamente de P1."
assert final_sword_p2 == 1, "FALHA: Item foi duplicado ou perdido em P2."
print("\nVERIFICAÇÃO DE SEGURANÇA: 0 duplicações bem-sucedidas detectadas.")