import threading
import time
import pytest

# Estado crítico compartilhado
account_balance = 1000  # Saldo inicial
lock = threading.Lock()
TRANSACTIONS = 1000
TRANSFER_AMOUNT = 1

def transfer_funds(amount):
    """Simula uma transação de transferência de forma segura."""
    global account_balance
    
    # Proteção da seção crítica
    with lock:
        # Simulação de operação atômica (leitura -> modificação -> escrita)
        current_balance = account_balance
        # Invariante de negócio: saldo não pode ficar negativo
        if current_balance >= amount:
            account_balance -= amount
        # else: Falha de invariante (saldo insuficiente) - Ignorado para este teste de conservação
    return True

def test_concurrency_integrity():
    """
    Executa 1000 transações concorrentes e valida a invariante de conservação de saldo.
    Este formato é compatível com pytest.
    """
    global account_balance
    
    # Resetar estado para garantir reprodutibilidade
    account_balance = 1000
    
    threads = []
    start_time = time.time()
    
    # Criar e iniciar threads
    for _ in range(TRANSACTIONS):
        thread = threading.Thread(target=transfer_funds, args=(TRANSFER_AMOUNT,))
        threads.append(thread)
        thread.start()
        
    # Esperar todas as threads terminarem
    for thread in threads:
        thread.join()
        
    end_time = time.time()
    
    # Verificação de Integridade de Estado (Invariante de Conservação)
    expected_final_balance = 1000 - (TRANSACTIONS * TRANSFER_AMOUNT)
    
    print(f"--- Teste de Concorrência Concluído ---")
    print(f"Tempo total: {end_time - start_time:.4f}s")
    print(f"Saldo Inicial: 1000")
    print(f"Saldo Final Observado: {account_balance}")
    print(f"Saldo Esperado (Invariante): {expected_final_balance}")
    
    # Assert final de sucesso
    assert account_balance == expected_final_balance, "FALHA DE INTEGRIDADE: O saldo final não corresponde ao esperado, indicando perda/duplicação de transações."
    print("SUCESSO: Integridade de estado mantida após 1000 transações concorrentes.")

# Nota: O bloco if __name__ == "__main__": foi removido para permitir a execução via pytest.