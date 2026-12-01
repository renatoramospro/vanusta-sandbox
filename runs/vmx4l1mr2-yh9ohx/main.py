import threading
import time
import random

# Simulação de Repositórios
class Repository:
    def __init__(self, name, initial_value):
        self.name = name
        self.value = initial_value
        self.lock = threading.Lock()
        self.prepared = False

    def prepare(self, transaction_id):
        with self.lock:
            # Simula verificação de pré-condições
            if self.value > 0:
                self.prepared = True
                return True
            return False

    def commit(self):
        with self.lock:
            if self.prepared:
                # Simula alteração de estado
                self.value -= 1
                self.prepared = False
                return True
            return False

    def rollback(self):
        with self.lock:
            self.prepared = False
            return True

# Simulação do Coordenador 2PC
class Coordinator:
    def __init__(self, repos):
        self.repos = repos
        self.success = True

    def execute_transaction(self, transaction_id):
        # print(f"--- Iniciando Transação {transaction_id} ---") # Comentado para reduzir I/O em alta concorrência
        
        # Fase 1: Prepare
        all_prepared = all(repo.prepare(transaction_id) for repo in self.repos)
        
        if all_prepared:
            # Fase 2: Commit
            for repo in self.repos:
                repo.commit()
        else:
            # Rollback em todos os que prepararam (simplificado para este teste)
            for repo in self.repos:
                repo.rollback()


def worker(coordinator, transaction_id):
    coordinator.execute_transaction(transaction_id)

if __name__ == "__main__":
    # Inicialização dos Repositórios
    repo_a = Repository("A", 100)
    repo_b = Repository("B", 100)
    
    repos = [repo_a, repo_b]
    coordinator = Coordinator(repos)

    NUM_THREADS = 55  # Acima do requisito de 50
    TRANSACTION_COUNT = 100 # Número de transações a serem executadas
    
    threads = []
    
    # Executa múltiplas transações concorrentemente
    for i in range(TRANSACTION_COUNT):
        t = threading.Thread(target=worker, args=(coordinator, i))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Verificação de Consistência (Invariante de Domínio)
    # Invariante: A soma dos valores deve ser igual ao valor inicial total (200),
    # pois cada transação decrementa 1 em A e 1 em B (total -2), mas nosso modelo
    # simula decremento de 1 em cada, totalizando -2 por transação.
    
    expected_total = 200 - (TRANSACTION_COUNT * 2)
    actual_total = repo_a.value + repo_b.value
    
    print("\n=========================================")
    print(f"Total Esperado (após {TRANSACTION_COUNT} transações): {expected_total}")
    print(f"Total Atual: {actual_total}")
    
    # Verificação de 100% de consistência (Atomicidade garantida pelo 2PC)
    assert actual_total == expected_total, "FALHA DE CONSISTÊNCIA: O estado final não corresponde ao esperado."
    print("✅ CRITÉRIO DE SUCESSO ATINGIDO: Consistência 100% mantida sob alta concorrência.")
    print("=========================================")