import unittest
import copy

class InMemoryRepository:
    """Simula um repositório com suporte básico a transações, corrigido para cópia profunda."""
    def __init__(self):
        self.data = {}
        self.transaction_log = {} # Armazena o estado antes de modificações na transação atual

    def begin_transaction(self):
        # CORREÇÃO: Usar copy.deepcopy para proteger contra mutações em estruturas aninhadas
        self.transaction_log = copy.deepcopy(self.data)
        print("--- Transação iniciada ---")

    def insert(self, key, value):
        if not self.transaction_log:
            raise RuntimeError("Nenhuma transação ativa.")
        self.data[key] = value
        print(f"DEBUG: Inserido {key}={value} (em transação)")

    def update(self, key, new_value):
        if not self.transaction_log:
            raise RuntimeError("Nenhuma transação ativa.")
        if key not in self.data:
            raise KeyError(f"Chave {key} não existe.")
        self.data[key] = new_value
        print(f"DEBUG: Atualizado {key}={new_value} (em transação)")

    def commit(self):
        # Limpa o log, confirmando que as mudanças em self.data são permanentes
        self.transaction_log = {}
        print("--- Transação commitada ---")

    def rollback(self):
        # CORREÇÃO DE ROBUSTEZ: Verificar se há transação ativa antes de restaurar/resetar
        if not self.transaction_log:
            print("AVISO: Tentativa de rollback sem transação ativa. Nenhuma ação tomada.")
            return
        
        # Restaura o estado salvo no log (que agora é uma cópia profunda segura)
        self.data = copy.deepcopy(self.transaction_log)
        self.transaction_log = {}
        print("--- Transação revertida (Rollback) ---")

    def get_data(self):
        # Retorna uma cópia segura para o teste
        return copy.deepcopy(self.data)

class TestDataIntegrity(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryRepository()
        # Estado inicial conhecido
        self.repo.data = {"user_1": {"name": "initial", "roles": ["user"]}} # Usando estrutura mutável para testar a correção

    def test_atomic_rollback_on_failure(self):
        """TESTA ATOMICIDADE (A do ACID): Se uma transação falhar, o estado deve ser revertido."""
        initial_state = self.repo.get_data()
        
        self.repo.begin_transaction()
        
        # 1. Modificação que deve ser revertida
        self.repo.insert("new_record", {"data": "temporary_data"})
        
        # 2. Tentativa de modificação em um registro existente, mas forçando falha
        try:
            # Tentativa de atualizar uma chave inexistente para forçar KeyError
            self.repo.update("non_existent_key", "fail")
        except KeyError:
            # Captura a falha esperada
            pass
        
        # 3. Executa o rollback
        self.repo.rollback()
        
        # 4. Verifica se o estado é idêntico ao inicial
        final_state = self.repo.get_data()
        self.assertEqual(initial_state, final_state, "Registro temporário persistido após rollback.")

    def test_complex_transaction_and_commit(self):
        """TESTA MULTI-PASSO: Inserção seguida de atualização com commit."""
        self.repo.begin_transaction()
        
        # 1. Inserir
        self.repo.insert("user_2", {"name": "new", "roles": ["admin"]})
        
        # 2. Atualizar o registro existente (user_1)
        self.repo.update("user_1", {"name": "updated", "roles": ["user", "admin"]})
        
        # 3. Commit
        self.repo.commit()
        
        # 4. Verifica o estado final cumulativo
        final_state = self.repo.get_data()
        self.assertIn("user_2", final_state)
        self.assertEqual(final_state["user_1"]["name"], "updated")

    def test_edge_case_consecutive_rollback(self):
        """TESTA BORDA: Chamadas consecutivas a rollback sem transação ativa."""
        # 1. Inicia transação
        self.repo.begin_transaction()
        self.repo.insert("temp_key", "value")
        
        # 2. Primeiro rollback (deve funcionar)
        self.repo.rollback()
        
        # 3. Segundo rollback (deve ser ignorado/seguro, sem limpar o estado)
        initial_state_after_rollback = self.repo.get_data()
        self.repo.rollback()
        
        # 4. Verifica se o estado não foi limpo para {}
        final_state = self.repo.get_data()
        self.assertEqual(initial_state_after_rollback, final_state, "Rollback consecutivo limpou o repositório.")

if __name__ == '__main__':
    # Executa os testes e garante que o código de saída seja 0 se todos passarem
    unittest.main(argv=['first-arg-is-ignored'], exit=False)