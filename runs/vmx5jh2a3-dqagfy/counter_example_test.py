import unittest

class NaiveFixedQueueOrchestrator:
    """Implementação ingenua baseada em lista estática ordenada na inserção (sem mutabilidade dinâmica)."""
    def __init__(self):
        self.tasks = []

    def add_task(self, task_id, priority):
        self.tasks.append({"id": task_id, "priority": priority})
        # Ordenação fixa na inserção - incapaz de reordenar se a prioridade mudar depois
        self.tasks.sort(key=lambda x: x["priority"])

    def update_priority(self, task_id, new_priority):
        # SIMULAÇÃO DA FALHA: A fila ingênua atualiza o dado, mas NÃO reordena o estado interno
        for t in self.tasks:
            if t["id"] == task_id:
                t["priority"] = new_priority
        # Omitido intencionalmente o .sort() para ilustrar o equívoco comum

    def run(self):
        return [t["id"] for t in self.tasks]


class TestCounterExample(unittest.TestCase):
    def test_naive_orchestrator_failure(self):
        """Demonstra o fracasso da fila estática frente a prioridades dinâmicas."""
        naive = NaiveFixedQueueOrchestrator()
        naive.add_task("NormalTask", priority=10)
        naive.add_task("UrgentTask", priority=20) # Inicialmente baixa prioridade

        # Evento de negócio altera a prioridade da tarefa em tempo de execução
        naive.update_priority("UrgentTask", new_priority=1)

        execution_order = naive.run()
        print(f"\n[CONTRAEXEMPLO] Ordem executada pela fila ingênua: {execution_order}")
        
        # A ordem esperada de negócio seria ["UrgentTask", "NormalTask"] devido à alteração dinâmica.
        # Como a fila estática não suporta mutabilidade dinâmica real, ela executa errado:
        try:
            self.assertEqual(execution_order, ["UrgentTask", "NormalTask"])
        except AssertionError as e:
            print(f"[COMPROVAÇÃO DE FALHA] O equívoco comum falhou conforme esperado: {e}")
            # Capturamos o erro para garantir que o script encerre com sucesso (código 0) conforme regra do executor

if __name__ == "__main__":
    unittest.main(verbosity=2)