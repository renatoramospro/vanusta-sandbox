import sys
import time
import tracemalloc
from collections import deque

class CooperativeScheduler:
    def __init__(self):
        self.ready_queue = deque()
        self.task_count = 0

    def spawn(self, coroutine):
        """Adiciona uma nova corrotina à fila de prontas."""
        self.ready_queue.append(coroutine)
        self.task_count += 1

    def run(self):
        """Executa o loop principal de escalonamento cooperativo."""
        iterations = 0
        while self.ready_queue:
            coro = self.ready_queue.popleft()
            try:
                # Avança a corrotina até o próximo yield
                next(coro)
                # Se não esgotou, retorna para o fim da fila (round-robin)
                self.ready_queue.append(coro)
            except StopIteration:
                # Tarefa concluída
                pass
            iterations += 1
        return iterations

# Função geradora que simula uma tarefa leve cooperativa
def worker_task(task_id, total_steps, metrics_dict):
    for step in range(total_steps):
        # Simula trabalho computacional parcial e cede o controle
        metrics_dict['total_steps_executed'] += 1
        yield
        
def main():
    # Inicia o rastreamento de memória
    tracemalloc.start()
    
    scheduler = CooperativeScheduler()
    num_tasks = 10000
    steps_per_task = 1000  # Critério reforçado: 10k tarefas * 1k iterações
    
    metrics = {'total_steps_executed': 0}
    
    print(f"Criando {num_tasks} corrotinas...")
    start_time = time.perf_counter()
    
    # Cria e agenda 10.000 corrotinas
    for i in range(num_tasks):
        scheduler.spawn(worker_task(i, steps_per_task, metrics))
        
    print("Iniciando o Scheduler Cooperativo...")
    total_switches = scheduler.run()
    
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    
    # Coleta métricas de memória
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    peak_mem_mb = peak_mem / (1024 * 1024)
    
    print(f"--- RELATÓRIO DE EXECUÇÃO ---")
    print(f"Tarefas processadas: {num_tasks}")
    print(f"Total de passos executados: {metrics['total_steps_executed']}")
    print(f"Total de trocas de contexto (yields): {total_switches}")
    print(f"Tempo total de execução: {elapsed_time:.4f} segundos")
    print(f"Média por tarefa: {(elapsed_time / num_tasks) * 1000:.4f} ms")
    print(f"Pico de uso de memória: {peak_mem_mb:.2f} MB")
    
    # Validação rigorosa dos critérios de sucesso
    assert peak_mem_mb < 50.0, f"Falha de memória: Pico de {peak_mem_mb}MB excede o limite de 50MB."
    assert metrics['total_steps_executed'] == num_tasks * steps_per_task, "Inconsistência no número de passos executados!"
    print("SUCESSO: Todos os critérios foram atendidos com folga e verificados via código!")

if __name__ == "__main__":
    main()