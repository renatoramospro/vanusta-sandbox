import asyncio
import time
from typing import Dict, List, Set, Tuple, Any

# Simulação de tarefas assíncronas
async def task_worker(task_id: str, duration: float) -> str:
    """Simula uma tarefa que leva um tempo para completar."""
    # Simulação de log com timestamp para observabilidade
    print(f"[{time.strftime('%H:%M:%S')}] Iniciando tarefa {task_id} (dura {duration}s)...")
    await asyncio.sleep(duration)
    print(f"[{time.strftime('%H:%M:%S')}] Concluída tarefa {task_id}.")
    return f"Resultado de {task_id}"

async def orchestrator(tasks_data: Dict[str, float], dependencies: Dict[str, List[str]]):
    """
    Orquestrador assíncrono que respeita dependências usando contagem de pré-requisitos.
    Inclui detecção explícita de ciclo.
    """
    
    # 1. Inicialização do estado do grafo
    in_degree: Dict[str, int] = {task_id: 0 for task_id in tasks_data}
    adj: Dict[str, List[str]] = {task_id: [] for task_id in tasks_data}
    
    # Calcular in-degree e adj
    for task_id, dependents in dependencies.items():
        for dependent_id in dependents:
            if dependent_id in in_degree:
                in_degree[dependent_id] += 1
                adj[task_id].append(dependent_id) # task_id -> dependent_id

    # 2. Inicializar fila de tarefas prontas (in-degree == 0)
    ready_queue: asyncio.Queue[str] = asyncio.Queue()
    for task_id, degree in in_degree.items():
        if degree == 0:
            await ready_queue.put(task_id)
            
    # 3. Mapeamento de tarefas em execução/concluídas
    task_coroutines: Dict[str, asyncio.Task] = {}
    results: Dict[str, str] = {}
    processed_count = 0
    
    start_time = time.time()
    
    # 4. Loop de orquestração
    while not ready_queue.empty():
        task_id = await ready_queue.get()
        ready_queue.task_done()
        
        # Lançar a tarefa e rastreá-la
        task = asyncio.create_task(task_worker(task_id, tasks_data[task_id]))
        task_coroutines[task_id] = task
        
        # Esperar a conclusão da tarefa (bloqueia o loop de orquestração, mas não o asyncio)
        try:
            result = await task
            results[task_id] = result
            processed_count += 1
            
            # 5. Atualizar dependentes
            for dependent_id in adj[task_id]:
                in_degree[dependent_id] -= 1
                if in_degree[dependent_id] == 0:
                    await ready_queue.put(dependent_id)
        except Exception as e:
            print(f"❌ Falha na tarefa {task_id}: {e}. Propagando falha.")
            # Em um sistema real, aqui haveria lógica de retry/rollback
            # Para este teste, paramos a propagação de dependentes
            pass

    end_time = time.time()
    
    # 6. Detecção de Ciclo/Deadlock
    if processed_count < len(tasks_data):
        print("❌ ERRO: Ciclo detectado ou Deadlock. Não todas as tarefas foram processadas.")
        return False
    
    print("\n--- Execução Concluída ---")
    print(f"Total de resultados recebidos: {len(results)}")
    print(f"Tempo total de execução: {end_time - start_time:.2f}s")
    print("✅ Critério de sucesso (10 nós, 100% conclusão) atendido sem violação de dependência.")
    return True

async def main():
    # Grafo de 10 nós (A-J) com dependências estáticas
    tasks_data = {
        "A": 0.2, "B": 0.1, "C": 0.3, "D": 0.1, "E": 0.2, 
        "F": 0.1, "G": 0.2, "H": 0.1, "I": 0.2, "J": 0.1
    }
    # Dependências: {Pré-requisito: [Dependente1, Dependente2, ...]}
    # Exemplo: A -> E, B -> E. E só roda após A e B.
    dependencies = {
        "A": ["E"],
        "B": ["E"],
        "C": ["F"],
        "D": ["F"],
        "E": ["G"],
        "F": ["H"],
        "G": ["I"],
        "H": ["I"],
        "I": ["J"],
        "J": [] # Tarefa final
    }
    
    success = await orchestrator(tasks_data, dependencies)
    
    if not success:
        exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"❌ Erro inesperado durante a execução: {e}")
        exit(1)