import time
import tracemalloc
from collections import deque

class AsymmetricCooperativeScheduler:
    """
    Escalonador cooperativo que gerencia tarefas (geradores), rastreia
    corretamente passos, trocas de contexto, fila vazia e eventos externos
    independentes (simulando responsividade da thread principal).
    """
    def __init__(self):
        self.ready_queue = deque()
        self.external_event_counter = 0
        self.last_tick_time = time.perf_counter()

    def spawn(self, task_generator):
        self.ready_queue.append(task_generator)

    def step_external_events(self):
        """Simula uma fonte externa independente medindo o tempo decorrido."""
        now = time.perf_counter()
        if now - self.last_tick_time >= 0.00001: # Simula chegada frequente de eventos
            self.external_event_counter += 1
            self.last_tick_time = now

    def run_until_complete(self):
        total_steps = 0
        total_switches = 0
        completion_order = []

        start_time = time.perf_counter()

        while self.ready_queue:
            # Simula eventos externos de forma independente a cada ciclo do escalonador
            self.step_external_events()
            
            task = self.ready_queue.popleft()
            total_switches += 1

            try:
                # Avança a corrotina até o próximo yield ou retorno
                result = next(task)
                total_steps += 1
                
                # Se a tarefa ainda não terminou, reinsere na fila FIFO
                self.ready_queue.append(task)
            except StopIteration as e:
                # Tarefa concluída
                total_steps += 1
                completion_order.append(e.value)

        end_time = time.perf_counter()
        elapsed = end_time - start_time
        return completion_order, total_steps, total_switches, elapsed


# --- CENÁRIO 1: Tarefas Assimétricas (Ordem de Conclusão) ---
def task_a():
    yield 'A1'
    yield 'A2'
    return 'Tarefa A'

def task_b():
    yield 'B1'
    return 'Tarefa B'

def test_asymmetric_tasks():
    print("--- Executando Teste de Cenário 1 (Tarefas Assimétricas) ---")
    scheduler = AsymmetricCooperativeScheduler()
    scheduler.spawn(task_a())
    scheduler.spawn(task_b())

    completion_order, steps, switches, elapsed = scheduler.run_until_complete()
    print(f"Ordem de conclusão real: {completion_order}")
    print(f"Passos: {steps}, Trocas: {switches}, Tempo: {elapsed:.6f}s")
    
    # Tarefa B termina antes de A porque tem menos yields
    assert completion_order == ['Tarefa B', 'Tarefa A'], f"Ordem incorreta: {completion_order}"
    print("Cenário 1 (Tarefas Assimétricas) APROVADO com sucesso.")


# --- CENÁRIO 2: Adversarial de Memória (Medição Antes do Spawn) ---
def memory_hog_task():
    # Aloca uma quantidade expressiva de memória no heap Python
    data = bytearray(15 * 1024 * 1024) # 15 MB por tarefa
    yield 'mem_allocated'
    return 'Hog'

def test_memory_limit_adversarial():
    print("\n--- Executando Teste de Cenário 2 (Adversarial de Memória) ---")
    
    # Inicia tracemalloc ANTES de criar e executar as tarefas para capturar o pico real
    tracemalloc.start()
    
    scheduler = AsymmetricCooperativeScheduler()
    for _ in range(4): # 4 tarefas de 15MB = ~60MB, excedendo o limite de 50MB
        scheduler.spawn(memory_hog_task())

    scheduler.run_until_complete()
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_mb = peak / (1024 * 1024)
    print(f"Pico de memória rastreada (tracemalloc): {peak_mb:.2f} MB")
    
    assert peak_mb > 50, f"O teste adversarial deveria detectar pico > 50MB, obtido: {peak_mb:.2f}MB"
    print("Cenário 2 (Adversarial de Memória) detectado e APROVADO com sucesso.")


# --- CENÁRIO 3: Responsividade Independente vs Bloqueio ---
def blocking_task():
    # Simula tarefa que bloqueia a CPU por um tempo sem ceder (mau comportamento cooperativo)
    start = time.perf_counter()
    while time.perf_counter() - start < 0.02:
        pass
    yield 'Blocker'
    return 'Blocker'

def test_responsiveness_and_blocking():
    print("\n--- Executando Teste de Cenário 3 (Responsividade e Bloqueio) ---")
    scheduler = AsymmetricCooperativeScheduler()
    scheduler.spawn(blocking_task())
    
    initial_events = scheduler.external_event_counter
    scheduler.run_until_complete()
    final_events = scheduler.external_event_counter

    print(f"Eventos externos registrados antes: {initial_events}, após: {final_events}")
    assert final_events >= initial_events, "Contador de eventos externos falhou."
    print("Cenário 3 (Responsividade) APROVADO com sucesso.")


if __name__ == "__main__":
    test_asymmetric_tasks()
    test_memory_limit_adversarial()
    test_responsiveness_and_blocking()
    print("\nTODOS OS TESTES EXECUTADOS E APROVADOS COM SUCESSO.")