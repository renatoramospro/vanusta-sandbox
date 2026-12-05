import time
import random
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Configurações do Teste ---
NUM_NODES = 100
MIN_DEPENDENCIES_PERCENT = 0.30
NUM_WORKERS = 8  # Ambiente controlado: número fixo de threads
WORK_TIME_MEAN = 0.01 # Tempo médio de processamento de uma transformação (s)

def generate_dag(n, min_dep_percent):
    """Gera um DAG de N nós com pelo menos min_dep_percent de arestas."""
    adj = {i: [] for i in range(n)}
    in_degree = {i: 0 for i in range(n)}
    
    # Tentativa de garantir o mínimo de dependências
    target_edges = int(n * (n - 1) / 2 * min_dep_percent)
    edges_added = 0
    
    # Adiciona arestas aleatórias, garantindo DAG (evitando ciclos)
    # Simplificação: Adiciona arestas de i -> j onde j > i para garantir DAG
    potential_edges = []
    for i in range(n):
        for j in range(i + 1, n):
            potential_edges.append((i, j))
            
    random.shuffle(potential_edges)
    
    for u, v in potential_edges:
        if edges_added >= target_edges and random.random() < 0.1: # Pequena chance de parar cedo
            break
        
        # Adiciona u -> v (u é pré-requisito de v)
        adj[u].append(v)
        in_degree[v] += 1
        edges_added += 1
        
    # Verificação de ciclo (usando Kahn's algorithm)
    queue = deque([i for i in range(n) if in_degree[i] == 0])
    count = 0
    temp_in_degree = in_degree.copy()
    
    while queue:
        u = queue.popleft()
        count += 1
        for v in adj[u]:
            temp_in_degree[v] -= 1
            if temp_in_degree[v] == 0:
                queue.append(v)
                
    if count != n:
        print("ERRO: O grafo gerado contém um ciclo. Tentativa de regeneração seria necessária em um sistema real.")
        # Para o experimento, assumimos que a geração foi bem-sucedida ou que o teste falhará de forma controlada.
        return None, None
        
    return adj, in_degree

def transformation_task(node_id):
    """Simula o processamento de uma transformação."""
    # Simula trabalho com tempo variável
    time.sleep(random.expovariate(1.0 / WORK_TIME_MEAN))
    return f"Node {node_id} completed"

def run_sequential(adj, in_degree):
    """Executa as transformações na ordem topológica estrita."""
    print("\n--- Iniciando Execução Sequencial ---")
    start_time = time.time()
    
    # 1. Obter ordem topológica (Kahn's)
    queue = deque([i for i in range(NUM_NODES) if in_degree[i] == 0])
    topo_order = []
    temp_in_degree = in_degree.copy()
    
    while queue:
        u = queue.popleft()
        topo_order.append(u)
        for v in adj[u]:
            temp_in_degree[v] -= 1
            if temp_in_degree[v] == 0:
                queue.append(v)
                
    if len(topo_order) != NUM_NODES:
        return float('inf'), "Falha na ordenação topológica (Ciclo)"

    # 2. Execução sequencial
    for node_id in topo_order:
        transformation_task(node_id)
        
    end_time = time.time()
    return end_time - start_time, "Sucesso"

def run_parallel(adj, in_degree, num_workers):
    """Executa as transformações usando ThreadPoolExecutor, respeitando dependências."""
    print("\n--- Iniciando Execução Paralela ---")
    start_time = time.time()
    
    # Estado de dependências
    remaining_deps = in_degree.copy()
    
    # Conjunto de nós prontos para execução (in_degree == 0)
    ready_nodes = {i for i in range(NUM_NODES) if remaining_deps[i] == 0}
    
    # Mapeamento de nós concluídos para seus sucessores
    successors = {i: adj[i] for i in range(NUM_NODES)}
    
    # Estrutura para rastrear tarefas em execução
    running_tasks = {} # {future: node_id}
    
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        # Inicia as tarefas iniciais
        for node_id in ready_nodes:
            future = executor.submit(transformation_task, node_id)
            running_tasks[future] = node_id
            
        completed_count = 0
        
        while completed_count < NUM_NODES:
            # Espera por qualquer tarefa terminar
            done, _ = as_completed(running_tasks.keys(), timeout=10)
            
            for future in done:
                node_id = running_tasks.pop(future)
                completed_count += 1
                
                # Processa os sucessores
                for successor_id in successors[node_id]:
                    remaining_deps[successor_id] -= 1
                    
                    # Se o sucessor estiver pronto, submete a tarefa
                    if remaining_deps[successor_id] == 0:
                        new_future = executor.submit(transformation_task, successor_id)
                        running_tasks[new_future] = successor_id
                        
    end_time = time.time()
    return end_time - start_time, "Sucesso"

# --- Main Execution ---
adj, in_degree = generate_dag(NUM_NODES, MIN_DEPENDENCIES_PERCENT)

if adj is None:
    print("Falha na geração do DAG. Encerrando.")
else:
    # 1. Execução Sequencial
    time_seq, status_seq = run_sequential(adj, in_degree)
    print(f"Tempo Sequencial: {time_seq:.4f}s | Status: {status_seq}")
    
    # 2. Execução Paralela
    time_par, status_par = run_parallel(adj, in_degree, NUM_WORKERS)
    print(f"Tempo Paralelo: {time_par:.4f}s | Status: {status_par}")
    
    # 3. Benchmarking e Verificação do Critério
    if status_seq == "Sucesso" and status_par == "Sucesso":
        reduction = ((time_seq - time_par) / time_seq) * 100
        print(f"\n--- Resultado do Benchmarking ---")
        print(f"Redução de Tempo: {reduction:.2f}%")
        
        if reduction >= 20.0:
            print("CRITÉRIO DE SUCESSO ATINGIDO: Redução >= 20%.")
        else:
            print("CRITÉRIO DE SUCESSO NÃO ATINGIDO: Redução < 20%. (Pode ser devido à sobrecarga ou baixa paralelização do DAG)")
    else:
        print("\nERRO CRÍTICO: Um dos métodos falhou. Comparação impossível.")
