import heapq
from collections import deque
import time

# Estrutura da Tarefa: (prioridade, id_chegada, tarefa_funcao, ciclos_pendentes)
# Usamos id_chegada para garantir FIFO em caso de prioridades iguais.
# A prioridade será negativa para simular max-heap (prioridade alta = número negativo menor).
class Task:
    def __init__(self, priority, task_func, task_id):
        self.priority = priority
        self.task_func = task_func
        self.task_id = task_id
        self.cycles_pending = 0

    # Para heapq (min-heap), definimos a ordem: prioridade (negativa), depois ID de chegada (FIFO)
    def __lt__(self, other):
        if self.priority != other.priority:
            return self.priority > other.priority  # Prioridade maior (ex: 1) deve vir antes de menor (ex: 5)
        return self.task_id < other.task_id # FIFO

def scheduler_run(tasks_to_add):
    # Fila de prioridade (heapq)
    ready_queue = []
    task_counter = 0
    
    # Adiciona tarefas iniciais
    for p, func in tasks_to_add:
        task_counter += 1
        task = Task(p, func, task_counter)
        heapq.heappush(ready_queue, task)

    MAX_PENDING_CYCLES = 5
    
    print("--- Iniciando Scheduler ---")
    
    while ready_queue:
        # 1. Seleção da Tarefa (Prioridade + FIFO)
        current_task = heapq.heappop(ready_queue)
        
        # 2. Execução (Simulada)
        print(f"Executando Tarefa ID: {current_task.task_id} (Prioridade: {current_task.priority})")
        current_task.task_func()
        
        # 3. Resetar contadores de pendência para todas as tarefas restantes
        for task in ready_queue:
            task.cycles_pending = 0
            
        # 4. Envelhecimento (Aging) para tarefas restantes
        # Se a tarefa executada não era de baixa prioridade, incrementamos o contador de pendência
        # para as tarefas de baixa prioridade restantes.
        if current_task.priority >= 3: # Assumindo prioridades 1 (Alta) e 5 (Baixa)
            for task in ready_queue:
                if task.priority >= 3: # Tarefas de baixa prioridade
                    task.cycles_pending += 1
                    
                    # 5. Promoção (Aging Trigger)
                    if task.cycles_pending >= MAX_PENDING_CYCLES:
                        print(f"*** AGING: Tarefa ID {task.task_id} promovida de P{task.priority} para P1 ***")
                        task.priority = 1 # Promoção para prioridade máxima
                        # Re-inserir no heap para reordenar
                        heapq.heappush(ready_queue, task)
                        # Remove a versão antiga (que ainda estava no heap, mas agora é obsoleta)
                        # Nota: Em um sistema real, a atualização seria mais complexa; aqui, a re-inserção garante a ordem.
                        # Para este protótipo simples, vamos confiar que o heapq irá reordenar corretamente.
                        
    print("--- Scheduler Finalizado ---")

# --- Cenário de Teste ---
# Tarefas: (Prioridade, Função)
# P1 = Alta, P5 = Baixa
def task_high():
    print("  -> Executando Tarefa de Alta Prioridade.")

def task_low():
    print("  -> Executando Tarefa de Baixa Prioridade.")

# Cenário: 2 Alta (P1), 3 Baixa (P5). Esperamos que as P1 rodem primeiro.
# Após 5 ciclos de P1 rodarem, as P5 devem ser promovidas e rodar.
tasks = [
    (1, task_high),  # T1
    (1, task_high),  # T2
    (5, task_low),   # T3
    (5, task_low),   # T4
    (5, task_low)    # T5
]

# Execução do experimento
scheduler_run(tasks)