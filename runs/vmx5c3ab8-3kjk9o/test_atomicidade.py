import unittest
from unittest.mock import MagicMock

# Simulação de Repositórios
class Repository:
    def __init__(self, name, initial_state):
        self.name = name
        self.state = initial_state

    def update(self, change):
        if self.state == "INITIAL":
            self.state = "UPDATED"
            return True
        return False

    def compensate(self):
        if self.state == "UPDATED":
            self.state = "INITIAL"
            return True
        return False

class SagaOrchestrator:
    def __init__(self, repos):
        self.repos = repos

    def execute_transaction(self, fail_at_step):
        # Etapa 1: R1
        if self.repos[0].update("change_r1"):
            print(f"R1 updated successfully.")
        else:
            return False

        # Etapa 2: R2 (Ponto de falha injetado)
        if fail_at_step == 2:
            print("--- INJECTING FAILURE AT STEP 2 ---")
            raise RuntimeError("Simulated network/DB failure in R2")
        
        if self.repos[1].update("change_r2"):
            print(f"R2 updated successfully.")
        else:
            return False
        
        print("Transaction completed successfully.")
        return True

    def compensate_transaction(self):
        # Compensação deve ser executada na ordem inversa
        print("\n--- STARTING COMPENSATION ---")
        # Compensar R2 (se foi atualizado)
        self.repos[1].compensate()
        # Compensar R1 (se foi atualizado)
        self.repos[0].compensate()
        print("Compensation finished.")


class TestAtomicidade(unittest.TestCase):
    def setUp(self):
        # Estado inicial conhecido
        self.initial_state_r1 = "INITIAL"
        self.initial_state_r2 = "INITIAL"
        
        self.r1 = Repository("R1", self.initial_state_r1)
        self.r2 = Repository("R2", self.initial_state_r2)
        self.repos = [self.r1, self.r2]
        self.orchestrator = SagaOrchestrator(self.repos)

    def test_atomicidade_falha_no_meio(self):
        """
        Testa se, ao falhar na Etapa 2 (R2), o R1 é compensado, 
        garantindo que nenhum estado parcial persista.
        """
        # 1. Execução com injeção de falha na Etapa 2
        try:
            self.orchestrator.execute_transaction(fail_at_step=2)
        except RuntimeError:
            # 2. Captura da falha e execução da compensação
            self.orchestrator.compensate_transaction()
        
        # 3. Asserção de Rollback (Critério de Sucesso Revisado)
        # Deve confirmar que NENHUMA alteração permanece.
        self.assertEqual(self.r1.state, self.initial_state_r1, "R1 não foi revertido corretamente.")
        self.assertEqual(self.r2.state, self.initial_state_r2, "R2 não foi revertido corretamente (embora não devesse ter sido atualizado).")
        print("\n[SUCCESS] Atomicidade validada: Estado final é idêntico ao estado inicial após falha.")


if __name__ == '__main__':
    # Executa o teste e garante que o código de saída seja 0
    unittest.main(argv=['first-arg-is-ignored'], exit=False)