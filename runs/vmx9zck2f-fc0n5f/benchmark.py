import time
import random
import os
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Configurações do Teste ---
NUM_NODES = 100
MIN_DEPENDENCIES_PERCENT = 0.30
NUM_WORKERS = os.cpu_count() if os.cpu_count() else 4 
WORK_TIME_MEAN = 0.01 # Tempo médio de processamento de uma transformação (s)

def worker_task(node_id):
    """Simula o processamento de uma transformação."""
    # Simula trabalho com variação gaussiana em torno da média
    work_time = max(0.001, random.gauss(WORK_TIME_MEAN, WORK_TIME_MEAN * 0.2))
    time.sleep(work_time)
    return node_id # Retorna o ID para facilitar a atualização de dependências

def generate_dag(n, min_dep_percent):
    """Gera um DAG de N nós com pelo menos min_dep_percent de arestas."""
    adj = {i: [] for i in range(n)}
    in_degree = {i: 0 for i in range(n)}
    
    max_possible_edges = n * (n - 1) / 2
    target_edges = int(max_possible_edges * min_dep_percent)
    edges_added = 0
    
    # Gera arestas i -> j onde j > i para garantir DAG
    potential_edges = []
    for i in range(n):
        for j in range(i + 1, n):
            potential_edges.append((i, j))
    
    # Seleciona arestas aleatoriamente até atingir o alvo
    if len(potential_edges) > target_edges:
        selected_edges = random.sample(potential_edges, target_edges)
    else:
        selected_edges = potential_edges

    for u, v in selected_edges:
        adj[u].append(v)
        in_degree[v] += 1
        edges_added += 1
        
    # Verificação de ciclo (embora a geração i->j com j>i garanta DAG, é bom manter a robustez)
    # Se houver ciclo, o scheduler falhará, mas a geração garante DAG.
    
    return adj, in_degree

def run_sequential(adj, initial_in_degree):
    """Executa as transformações em ordem topológica sequencialmente."""
    # Usamos uma cópia do in_degree para simular o estado inicial
    in_degree = initial_in_degree.copy()
    
    # Inicializa a fila de nós prontos (in_degree == 0)
    ready_nodes = deque([node for node, degree in in_degree.items() if degree == 0])
    
    start_time = time.time()
    processed_count = 0
    
    while ready_nodes:
        u = ready_nodes.popleft()
        processed_count += 1
        
        # Processa o nó u (simulação de trabalho)
        time.sleep(WORK_TIME_MEAN) 
        
        # Atualiza dependências dos vizinhos
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                ready_nodes.append(v)
                
    end_time = time.time()
    
    if processed_count != NUM_NODES:
        return end_time - start_time, "Falha (Ciclo detectado ou nós não processados)"
    return end_time - start_time, "Sucesso"

def run_parallel(adj, initial_in_degree, num_workers):
    """Executa as transformações paralelamente usando ThreadPoolExecutor."""
    # Copia o estado inicial
    in_degree = initial_in_degree.copy()
    
    # Inicializa o conjunto de nós prontos (in_degree == 0)
    ready_nodes = {node for node, degree in in_degree.items() if degree == 0}
    
    start_time = time.time()
    processed_count = 0
    
    # Mapeamento de Future para Node ID para facilitar a atualização
    running_tasks = {} 
    
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        # Submete os nós iniciais
        for node_id in list(ready_nodes):
            future = executor.submit(worker_task, node_id)
            running_tasks[future] = node_id
            ready_nodes.remove(node_id)

        # Loop de feedback: Espera tarefas terminarem e libera novas
        while running_tasks:
            # Espera qualquer tarefa terminar (correção do ValueError)
            done_future = as_completed(running_tasks.keys())
            
            for future in done_future:
                node_id = running_tasks[future]
                processed_count += 1
                
                # 1. Remove da lista de tarefas em execução
                del running_tasks[future]
                
                # 2. Libera dependências dos vizinhos
                for v in adj[node_id]:
                    in_degree[v] -= 1
                    
                    # 3. Identifica novos nós prontos e os submete
                    if in_degree[v] == 0:
                        # Adiciona ao conjunto de prontos e submete
                        ready_nodes.add(v)
                        new_future = executor.submit(worker_task, v)
                        running_tasks[new_future] = v
                        
    end_time = time.time()
    
    if processed_count != NUM_NODES:
        return end_time - start_time, "Falha (Ciclo detectado ou nós não processados)"
    return end_time - start_time, "Sucesso"


if __name__ == "__main__":
    # 1. Geração do DAG
    adj, in_degree = generate_dag(NUM_NODES, MIN_DEPENDENCIES_PERCENT)
    
    if adj is None:
        print("Falha na geração do DAG. Encerrando.")
    else:
        # 2. Execução Sequencial
        time_seq, status_seq = run_sequential(adj, in_degree)
        print(f"Tempo Sequencial: {time_seq:.4f}s | Status: {status_seq}")
        
        # 3. Execução Paralela
        time_par, status_par = run_parallel(adj, in_degree, NUM_WORKERS)
        print(f"Tempo Paralelo: {time_par:.4f}s | Status: {status_par}")
        
        # 4. Benchmarking e Verificação do Critério
        if status_seq == "Sucesso" and status_par == "Sucesso":
            if time_seq > 0:
                reduction = ((time_seq - time_par) / time_seq) * 100
                print(f"\n--- Resultado do Benchmarking ---")
                print(f"Redução de Tempo: {reduction:.2f}%")
                
                if reduction >= 20.0:
                    print("CRITÉRIO DE SUCESSO ATINGIDO: Redução >= 20%.")
                else:
                    print("CRITÉRIO DE SUCESSO NÃO ATINGIDO: Redução < 20%. (Pode ser devido à sobrecarga ou baixa paralelização do DAG)")
            else:
                print("ERRO: Tempo sequencial zero, impossível calcular redução.")
        else:
            print("\nERRO CRÍTICO: Um dos métodos falhou. Comparação impossível.")