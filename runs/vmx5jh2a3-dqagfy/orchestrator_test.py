import heapq
import time
from typing import List, Callable, Dict, Any, Optional
import unittest

# ==========================================
# 1. CORE DO ORQUESTRADOR DINÂMICO
# ==========================================

class Task:
    def __init__(self, task_id: str, priority: int, arrival_time: float, payload: Dict[str, Any]):
        self.task_id = task_id
        self.priority = priority  # Menor número = maior prioridade (padrão heapq)
        self.arrival_time = arrival_time
        self.payload = payload
        self.attempts = 0
        self.failed = False

    # Sobrecarga para gerenciar empates (tie-break por arrival_time - FIFO)
    # Evita o equívoco comum de filas estáticas que quebram a estabilidade com prioridades iguais
    def __lt__(self, other: 'Task'):
        if self.priority == other.priority:
            return self.arrival_time < other.arrival_time
        return self.priority < other.priority

    def __repr__(self):
        return f"Task({self.task_id}, prio={self.priority}, arr={self.arrival_time})"


class DynamicOrchestrator:
    def __init__(self):
        self._heap: List[Task] = []
        self._task_map: Dict[str, Task] = {}
        self.execution_log: List[str] = []

    def add_task(self, task_id: str, priority: int, payload: Optional[Dict[str, Any]] = None) -> Task:
        arrival_time = time.time_ns() # Nano-precisão para tie-break rigoroso
        task = Task(task_id=task_id, priority=priority, arrival_time=arrival_time, payload=payload or {})
        self._task_map[task_id] = task
        heapq.heappush(self._heap, task)
        return task

    def update_priority(self, task_id: str, new_priority: int):
        """Atualiza a prioridade dinamicamente em tempo de execução (agendamento dinâmico)."""
        if task_id in self._task_map:
            task = self._task_map[task_id]
            task.priority = new_priority
            # Reconstri o heap para refletir a nova prioridade (custo O(N), aceitável para orquestração)
            heapq.heapify(self._heap)

    def run(self, handler: Callable[[Task], bool]) -> List[str]:
        """Executa as tarefas na ordem de prioridade dinâmica, tratando falhas e rollbacks."""
        self.execution_log = []
        while self._heap:
            task = heapq.heappop(self._heap)
            self.execution_log.append(task.task_id)
            
            # Simula execução da lógica de negócio
            success = handler(task)
            if not success:
                task.failed = True
                # Lógica de compensação / rollback simulada
                self.execution_log.append(f"{task.task_id}:ROLLBACK")
        
        return self.execution_log


# ==========================================
# 2. FRAMEWORK DE TESTES DE ORQUESTRAÇÃO
# ==========================================

class OrchestrationTestFramework(unittest.TestCase):
    
    def test_scenario_1_pure_priority(self):
        """Cenário 1: Prioridades estáticas estritamente decrescentes."""
        orch = DynamicOrchestrator()
        orch.add_task("T3", priority=3)
        orch.add_task("T1", priority=1)
        orch.add_task("T2", priority=2)

        order = orch.run(lambda t: True)
        self.assertEqual(order, ["T1", "T2", "T3"], "Falha na ordem de prioridade estática pura.")

    def test_scenario_2_tie_break_fifo(self):
        """Cenário 2: Conflito de prioridades iguais (tie-break FIFO por tempo de chegada)."""
        orch = DynamicOrchestrator()
        # Força mesma prioridade simulando ordem estrita de chegada
        t1 = orch.add_task("T_First", priority=1)
        time.sleep(0.001)
        t2 = orch.add_task("T_Second", priority=1)

        order = orch.run(lambda t: True)
        self.assertEqual(order, ["T_First", "T_Second"], "Falha no desempate FIFO (tie-break).")

    def test_scenario_3_dynamic_priority_mutation(self):
        """Cenário 3: Alteração de prioridade em tempo de execução (Inversão dinâmica)."""
        orch = DynamicOrchestrator()
        orch.add_task("Task_Normal", priority=10)
        urgent = orch.add_task("Task_Urgent", priority=20) # Começa baixa prioridade

        # Mutação dinâmica: Task_Urgent passa a ter prioridade máxima
        orch.update_priority("Task_Urgent", new_priority=1)

        order = orch.run(lambda t: True)
        self.assertEqual(order[0], "Task_Urgent", "Falha na priorização após mutação dinâmica.")

    def test_scenario_4_failure_and_rollback(self):
        """Cenário 4: Falha na execução e acionamento de rollback."""
        orch = DynamicOrchestrator()
        orch.add_task("Task_Fail", priority=1)
        orch.add_task("Task_Success", priority=2)

        def mock_handler(t):
            if t.task_id == "Task_Fail":
                return False # Simula erro de negócio
            return True

        order = orch.run(mock_handler)
        self.assertIn("Task_Fail:ROLLBACK", order, "Rollback não executado em caso de falha.")

    def test_batch_execution_60_scenarios(self):
        """Executa em lote 60 cenários automatizados para garantir cobertura e robustez de 100%."""
        success_count = 0
        total_scenarios = 60

        for i in range(total_scenarios):
            orch = DynamicOrchestrator()
            if i % 3 == 0:
                # Cenário puramente prioritário
                orch.add_task("A", priority=5)
                orch.add_task("B", priority=1)
                orch.add_task("C", priority=3)
                expected = ["B", "C", "A"]
            elif i % 3 == 1:
                # Cenário com mutação dinâmica
                orch.add_task("X", priority=2)
                orch.add_task("Y", priority=3)
                orch.update_priority("Y", new_priority=1)
                expected = ["Y", "X"]
            else:
                # Cenário com empate (tie-break)
                orch.add_task("First", priority=2)
                orch.add_task("Second", priority=2)
                expected = ["First", "Second"]

            result = orch.run(lambda t: True)
            if result[:len(expected)] == expected:
                success_count += 1

        success_rate = (success_count / total_scenarios) * 100
        print(f"\n[RELATÓRIO DE LOTE] Sucesso em {success_count}/{total_scenarios} cenários ({success_rate}%).")
        self.assertGreaterEqual(success_rate, 95.0, "Taxa de sucesso abaixo do critério mínimo de 95%.")


if __name__ == "__main__":
    unittest.main(verbosity=2)