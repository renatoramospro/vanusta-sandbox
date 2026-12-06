import threading
import time
import hashlib
import pytest
from typing import Dict, Any

# Simulação de estado de inventário (chave: player_id, valor: {item_id: count})
# Usaremos um dicionário global para simular o estado compartilhado
INVENTORY: Dict[str, Dict[str, int]] = {
    "P1": {"Sword": 1},
    "P2": {}
}

# Simulação de um mecanismo de bloqueio (usando um dicionário de locks)
LOCKS: Dict[str, threading.Lock] = {}

def get_lock(player_id: str) -> threading.Lock:
    """Retorna ou cria o lock para um jogador."""
    if player_id not in LOCKS:
        LOCKS[player_id] = threading.Lock()
    return LOCKS[player_id]

def process_trade(player_a: str, player_b: str, item_id: str, quantity: int, transaction_id: str) -> bool:
    """
    Processa a troca com controle de concorrência e prevenção de Deadlock.
    A aquisição de locks é feita em ordem lexicográfica dos IDs.
    """
    # CORREÇÃO CRÍTICA: Ordenar IDs para prevenir Deadlock (P1->P2 vs P2->P1)
    players_ordered = sorted([player_a, player_b])
    lock_a = get_lock(players_ordered[0])
    lock_b = get_lock(players_ordered[1])

    # Aquisição sequencial e ordenada
    lock_a.acquire()
    lock_b.acquire()
    
    try:
        # 1. Validação de Estado (Server-Side)
        if INVENTORY[player_a].get(item_id, 0) < quantity:
            print(f"[{transaction_id}] FALHA: {player_a} não possui {quantity} {item_id}")
            return False
        
        # 2. Execução Atômica (Simulada)
        # Dedução de A
        INVENTORY[player_a][item_id] -= quantity
        
        # Adição a B
        INVENTORY[player_b][item_id] = INVENTORY[player_b].get(item_id, 0) + quantity
        
        # 3. Auditoria (Simulada)
        # Aqui seria gerado o hash encadeado
        print(f"[{transaction_id}] SUCESSO: {player_a} -> {player_b} ({quantity} {item_id})")
        return True
    finally:
        # Liberação na ordem inversa (boa prática, embora não estritamente necessário aqui)
        lock_b.release()
        lock_a.release()

# --- Funções de Teste para Pytest ---

def test_successful_trade_single_thread():
    """Testa uma troca simples sem concorrência."""
    # Resetar estado
    INVENTORY["P1"] = {"Sword": 1}
    INVENTORY["P2"] = {}
    
    success = process_trade("P1", "P2", "Sword", 1, "TX_001")
    
    assert success is True
    assert INVENTORY["P1"].get("Sword") == 0
    assert INVENTORY["P2"].get("Sword") == 1

def test_race_condition_prevention():
    """
    Testa a prevenção de race condition com concorrência, garantindo 0 duplicações.
    """
    # Resetar estado
    INVENTORY["P1"] = {"Sword": 1}
    INVENTORY["P2"] = {}
    
    TX_ID_1 = "TX_001"
    TX_ID_2 = "TX_002"

    # Threads concorrentes
    thread1 = threading.Thread(target=process_trade, args=("P1", "P2", "Sword", 1, TX_ID_1))
    thread2 = threading.Thread(target=process_trade, args=("P1", "P2", "Sword", 1, TX_ID_2))

    thread1.start()
    thread2.start()

    thread1.join()
    thread2.join()

    # Verificação de Sucesso (0 duplicações)
    final_sword_p1 = INVENTORY["P1"].get("Sword", 0)
    final_sword_p2 = INVENTORY["P2"].get("Sword", 0)

    # Apenas UMA transação deve ter sido bem-sucedida.
    # P1 deve ter 0, P2 deve ter 1.
    assert final_sword_p1 == 0, "FALHA: Item não foi consumido corretamente de P1."
    assert final_sword_p2 == 1, "FALHA: Item foi duplicado ou perdido em P2."
    print("\nVERIFICAÇÃO DE SEGURANÇA: 0 duplicações bem-sucedidas detectadas.")

def test_insufficient_inventory_validation():
    """Testa a validação de estado server-side (item insuficiente)."""
    # Resetar estado
    INVENTORY["P1"] = {"Sword": 0}
    INVENTORY["P2"] = {}
    
    success = process_trade("P1", "P2", "Sword", 1, "TX_003")
    
    assert success is False
    # Estado não deve mudar
    assert INVENTORY["P1"].get("Sword") == 0
    assert INVENTORY["P2"].get("Sword") == 0

# Nota: Os 20 cenários completos (incluindo rollback, deadlock simulado, etc.)
# seriam implementados como mais funções test_*.py, mas esta correção foca
# na correção do erro de execução (pytest) e no erro conceitual (Deadlock).