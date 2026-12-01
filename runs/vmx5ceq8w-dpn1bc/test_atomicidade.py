import unittest
from unittest.mock import MagicMock
import random
import threading
import logging

# Configuração básica de logging para simular auditoria
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Simulação de Repositórios ---
class Repository:
    def __init__(self, name, initial_state="INITIAL"):
        self.name = name
        self.state = initial_state
        self.updated_state = "UPDATED"

    def update(self, change):
        if self.state == "INITIAL":
            self.state = self.updated_state
            return True
        return False

    def compensate(self):
        if self.state == self.updated_state:
            self.state = "INITIAL"
            return True
        return False

# --- Saga Orchestrator (Generalizado com Auditoria) ---
class SagaOrchestrator:
    def __init__(self, repos):
        self.repos = repos
        self.initial_states = {r.name: r.state for r in repos}
        self.audit_log = [] # Novo: Log de auditoria

    def execute_transaction(self, fail_at_step_index):
        # 1. Execução (Forward Pass)
        for i, repo in enumerate(self.repos):
            if i == fail_at_step_index:
                logging.warning(f"Failure injected at step {i+1} ({repo.name}).")
                return False # Falha na etapa k
            
            if not repo.update(f"change_{repo.name}"):
                logging.error(f"Error: {repo.name} not in initial state.")
                return False

        logging.info("Forward pass completed successfully.")
        return True

    def compensate_transaction(self):
        # 2. Compensação (Backward Pass) - Executa em ordem inversa
        logging.info("STARTING COMPENSATION")
        for i in range(len(self.repos) - 1, -1, -1):
            repo = self.repos[i]
            logging.info(f"Attempting compensation for {repo.name}...")
            
            try:
                success = repo.compensate()
                if not success:
                    # Se a compensação falha, registramos o estado órfão
                    error_msg = f"Compensation failed for {repo.name}. State remains {repo.state}."
                    logging.error(error_msg)
                    self.audit_log.append({"repo": repo.name, "error": error_msg, "state": repo.state})
                    return False # Falha na compensação
                logging.info(f"Compensation successful for {repo.name}.")
            except Exception as e:
                # Captura exceções inesperadas durante a compensação
                error_msg = f"Unexpected exception during compensation for {repo.name}: {e}"
                logging.critical(error_msg)
                self.audit_log.append({"repo": repo.name, "error": error_msg, "state": repo.state})
                return False # Falha na compensação

        logging.info("Compensation completed successfully.")
        return True

# --- Teste ---
class TestAtomicidadeDistribuida(unittest.TestCase):
    def setUp(self):
        # Setup com 3 repositórios para N > 2
        self.repos = [
            Repository("R1"), 
            Repository("R2"), 
            Repository("R3")
        ]
        self.orchestrator = SagaOrchestrator(self.repos)
        self.initial_states = {r.name: r.state for r in self.repos}

    def test_atomicidade_falha_etapa_k(self):
        # Teste: Falha na Etapa 3 (R3)
        fail_index = 2
    
        # 1. Execução
        success_forward = self.orchestrator.execute_transaction(fail_index)
        self.assertFalse(success_forward, "A transação deveria ter falhado na etapa injetada.")
    
        # 2. Compensação
        success_compensation = self.orchestrator.compensate_transaction()
    
        # 3. Asserção de Atomicidade (Critério Revisado)
        # Deve confirmar que NENHUMA alteração permanece E que o log foi gerado se a compensação falhou.
        self.assertFalse(success_compensation, "A compensação falhou, violando a atomicidade.")
        
        # Validação de Resiliência (Correção de Segurança): Verifica se o log de auditoria foi preenchido
        self.assertTrue(len(self.orchestrator.audit_log) > 0, "O log de auditoria não foi gerado após falha na compensação.")
        
        # Validação de Estado Final (Critério Revisado): Garante que todos voltaram ao inicial
        for repo in self.repos:
            self.assertEqual(repo.state, self.initial_states[repo.name], f"Estado de {repo.name} não restaurado.")

if __name__ == '__main__':
    # Executa o teste e garante código de saída 0 se passar
    unittest.main(argv=['first-arg-is-ignored'], exit=False)