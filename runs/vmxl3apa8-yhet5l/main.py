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
    """
    
    # 1. Inicialização do estado do grafo
    # In-degree: Quantos pré-requisitos cada tarefa tem
    in_degree: Dict[str, int] = {task_id: 0 for task_id in tasks_data}
    # Adjacency list (para saber quem depende de quem)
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
    
    start_time = time.time()
    
    # 4. Loop de orquestração
    while in_degree:
        if ready_queue.empty() and len(task_coroutines) > 0:
            # Se a fila está vazia, mas há tarefas em execução, esperamos que uma termine
            await asyncio.sleep(0.01)
            continue
        
        if ready_queue.empty() and len(task_coroutines) == 0 and in_degree:
            # Se a fila está vazia, não há tarefas em execução, mas ainda há nós não processados -> Deadlock/Ciclo
            print("\n❌ ERRO: Deadlock ou Ciclo detectado. Fila de prontos vazia e tarefas em execução zero.")
            return False

        # Pega a próxima tarefa pronta
        task_id = await ready_queue.get()
        
        # Cria e inicia a corrotina
        task = asyncio.create_task(task_worker(task_id, tasks_data[task_id]))
        task_coroutines[task_id] = task
        
        # Espera a conclusão da tarefa (usamos um wrapper para processar o resultado)
        async def process_task(tid: str, task_obj: asyncio.Task):
            try:
                result = await task_obj
                results[tid] = result
                
                # 5. Atualizar dependências dos vizinhos
                for dependent_id in adj[tid]:
                    in_degree[dependent_id] -= 1
                    if in_degree[dependent_id] == 0:
                        await ready_queue.put(dependent_id)
            except Exception as e:
                # Tratamento de falha (simplificado: aborta o pipeline)
                print(f"❌ FALHA na tarefa {tid}: {e}")
                # Em um sistema real, aqui haveria lógica de retry/rollback
                return False
            return True

        # Substitui a tarefa original pelo wrapper de processamento
        task_coroutines[task_id] = asyncio.create_task(process_task(task_id, task))
        
    # Aguarda a conclusão de todos os wrappers de processamento
    await asyncio.gather(*task_coroutines.values(), return_exceptions=True)
    
    end_time = time.time()
    
    # 6. Verificação final
    if len(results) == len(tasks_data):
        print("\n--- Execução Concluída ---")
        print(f"Total de resultados recebidos: {len(results)}")
        print(f"Tempo total de execução: {end_time - start_time:.2f}s")
        print("✅ Critério de sucesso (10 nós, 100% conclusão) atendido com respeito às dependências.")
        return True
    else:
        print("\n❌ FALHA: Não todas as tarefas foram concluídas, indicando falha ou deadlock não detectado.")
        return False


async def main():
    # 1. Definição das tarefas (10 nós)
    tasks_data = {
        "A": 0.5, "B": 0.3, "C": 0.7, "D": 0.2, "E": 0.4,
        "F": 0.1, "G": 0.6, "H": 0.3, "I": 0.2, "J": 0.5,
    } 
    # 2. Definição das dependências estáticas (DAG)
    dependencies: Dict[str, List[str]] = {
        "A": ["C", "J"],
        "B": ["C"],
        "C": ["E"],
        "D": ["E"],
        "E": ["F"],
        "F": [],
        "G": ["H"],
        "H": ["I"],
        "I": ["J"],
        "J": [],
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