import unittest

class InMemoryRepository:
    """Simula um repositório com suporte básico a transações."""
    def __init__(self):
        self.data = {}
        self.transaction_log = {} # Armazena o estado antes de modificações na transação atual

    def begin_transaction(self):
        # Salva um snapshot do estado atual para rollback
        self.transaction_log = self.data.copy()
        print("--- Transação iniciada ---")

    def insert(self, key, value):
        if not self.transaction_log:
            raise RuntimeError("Nenhuma transação ativa.")
        # Modifica o estado temporário (simulado por sobrescrever o estado principal após commit)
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
        # Em um sistema real, o commit finaliza as mudanças. Aqui, o estado 'self.data' já reflete as mudanças.
        self.transaction_log = {}
        print("--- Transação commitada ---")

    def rollback(self):
        # Restaura o estado salvo no log
        self.data = self.transaction_log.copy()
        self.transaction_log = {}
        print("--- Transação revertida (Rollback) ---")

    def get_data(self):
        return self.data.copy()

class TestDataIntegrity(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryRepository()
        # Estado inicial conhecido
        self.repo.data = {"user_1": "initial_value"}

    def test_atomic_rollback_on_failure(self):
        """
        TESTA ATOMICIDADE (A do ACID): Se uma transação falhar, o estado deve ser revertido.
        """
        initial_state = self.repo.get_data()
        
        self.repo.begin_transaction()
        
        # 1. Modificação que deve ser revertida
        self.repo.insert("new_record", "temporary_data")
        
        # 2. Tentativa de operação inválida (simulando falha de negócio/constraint)
        # Vamos forçar um erro que levaria ao rollback
        try:
            self.repo.update("non_existent_key", "fail")
        except KeyError:
            # Capturamos a falha esperada e procedemos ao rollback
            self.repo.rollback()
        
        # VERIFICAÇÃO CRÍTICA: O estado deve ser idêntico ao inicial
        final_state = self.repo.get_data()
        self.assertEqual(initial_state, final_state, 
                         "A atomicidade falhou: o estado não foi revertido após a falha da transação.")
        
        # Verifica se o registro temporário não existe
        self.assertNotIn("new_record", final_state, "Registro temporário persistido após rollback.")

if __name__ == '__main__':
    # Executa os testes e garante que o código de saída seja 0 se todos passarem
    unittest.main(argv=['first-arg-is-ignored'], exit=False)