import random
import copy

class TransactionalStore:
    def __init__(self, initial_state):
        # Estado persistente simulado
        self.state = initial_state
        # Log de transação (snapshot antes da modificação)
        self.undo_log = None
        self.in_transaction = False

    def begin(self):
        if self.in_transaction:
            raise RuntimeError("Já existe uma transação ativa.")
        # Salva um snapshot do estado atual para rollback
        self.undo_log = copy.deepcopy(self.state)
        self.in_transaction = True
        print("--- Transação iniciada. Snapshot salvo.")

    def update(self, key, value):
        if not self.in_transaction:
            raise RuntimeError("Nenhuma transação ativa para atualizar.")
        # Aplica a mudança ao estado temporário (dentro da transação)
        self.state[key] = value
        print(f"  [UPDATE] {key} = {value} (Estado temporário alterado)")

    def commit(self):
        if not self.in_transaction:
            raise RuntimeError("Nenhuma transação ativa para commitar.")
        # Em um sistema real, aqui haveria escrita durável (WAL/DB commit)
        self.undo_log = None  # Limpa o log de undo após sucesso
        self.in_transaction = False
        print("+++ COMMIT SUCESSO: Estado finalizado e durável. +++")
        return True

    def rollback(self):
        if not self.in_transaction:
            raise RuntimeError("Nenhuma transação ativa para rollback.")
        # Restaura o estado a partir do snapshot salvo
        self.state = copy.deepcopy(self.undo_log)
        self.undo_log = None
        self.in_transaction = False
        print("--- ROLLBACK EXECUTADO: Estado restaurado ao snapshot inicial. ---")
        return True

def simulate_transaction(store, should_fail_during_commit=False):
    initial_state_snapshot = copy.deepcopy(store.state)
    print("\n=======================================================")
    print(f"INÍCIO DA SIMULAÇÃO. Estado inicial: {initial_state_snapshot}")
    
    try:
        store.begin()
        store.update("counter", 10)
        store.update("data", "novo_valor")

        if should_fail_during_commit:
            print("\n!!! SIMULANDO FALHA CRÍTICA DURANTE O COMMIT !!!")
            # Simula falha de I/O ou rede antes do commit ser finalizado
            raise IOError("Falha de persistência simulada.")
        
        store.commit()
        return True # Sucesso total

    except (RuntimeError, IOError) as e:
        print(f"ERRO CAPTURADO: {e}")
        # O mecanismo transacional deve forçar o rollback em caso de erro
        if store.in_transaction:
            store.rollback()
        return False # Falha na transação

# --- Testes ---

# 1. Cenário de Sucesso (Commit)
store_success = TransactionalStore({"counter": 5, "data": "antigo"})
success_result = simulate_transaction(store_success, should_fail_during_commit=False)

# 2. Cenário de Falha (Rollback)
store_failure = TransactionalStore({"counter": 5, "data": "antigo"})
failure_result = simulate_transaction(store_failure, should_fail_during_commit=True)

# Verificação de Integridade (Pós-Rollback)
initial_state = {"counter": 5, "data": "antigo"}
integrity_check_success = store_failure.state == initial_state
integrity_check_success_commit = store_success.state == initial_state

print("\n=======================================================")
print(f"Resultado do Commit: {success_result}")
print(f"Resultado do Rollback: {failure_result}")
print(f"Verificação de Integridade Pós-Rollback (Deve ser True): {integrity_check_success}")
print(f"Verificação de Integridade Pós-Commit (Deve ser True): {integrity_check_success_commit}")

# Assert final para garantir que o experimento termina com sucesso (código 0)
assert success_result is True
assert failure_result is False
assert integrity_check_success is True
assert integrity_check_success_commit is True
print("\n✅ Experimento concluído com sucesso: Atomicidade garantida.")