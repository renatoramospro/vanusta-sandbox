import time
import random
import os
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Configurações do Teste ---
NUM_NODES = 100
MIN_DEPENDENCIES_PERCENT = 0.30
# Correção: Usar contagem de CPU para um ambiente mais realista
NUM_WORKERS = os.cpu_count() if os.cpu_count() else 4 
WORK_TIME_MEAN = 0.01 # Tempo médio de processamento de uma transformação (s)

def worker_task(node_id):
    """Simula o processamento de uma transformação."""
    # Simula trabalho com variação gaussiana em torno da média
    work_time = max(0.001, random.gauss(WORK_TIME_MEAN, WORK_TIME_MEAN * 0.2))
    time.sleep(work_time)
    return f"Node {node_id} completed"

def generate_dag(n, min_dep_percent):
    """Gera um DAG de N nós com pelo menos min_dep_percent de arestas."""
    adj = {i: [] for i in range(n)}
    in_degree = {i: 0 for i in range(n)}
    
    # Tentativa de garantir o mínimo de dependências
    max_possible_edges = n * (n - 1) / 2
    target_edges = int(max_possible_edges * min_dep_percent)
    edges_added = 0
    
    # Gera arestas i -> j onde j > i para garantir DAG
    potential_edges = []
    for i in range(n):
        for j in range(i + 1, n):
            potential_edges.append((i, j))
            
    random.shuffle(potential_edges)
    
    # Adiciona arestas até atingir o alvo ou esgotar as possibilidades
    for u, v in potential_edges:
        if edges_added >= target_edges and random.random() < 0.1:
            break
        
        adj[u].append(v)
        in_degree[v] += 1
        edges_added += 1
        
    return adj, in_degree

def run_sequential(adj, initial_in_degree):
    """Executa todas as transformações em ordem topológica sequencialmente."""
    # Usamos uma cópia do in_degree para simular o estado
    in_degree = initial_in_degree.copy()
    
    # Inicializa a fila com nós de in_degree 0
    queue = deque([i for i, degree in in_degree.items() if degree == 0])
    
    start_time = time.time()
    nodes_processed = 0
    
    while queue:
        u = queue.popleft()
        # Simula o trabalho
        worker_task(u) 
        nodes_processed += 1
        
        # Atualiza dependências dos vizinhos
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)
                
    end_time = time.time()
    
    if nodes_processed != len(adj):
        return 0.0, "Falha (Ciclo detectado)"
    return end_time - start_time, "Sucesso"

def run_parallel(adj, initial_in_degree, num_workers):
    """Executa transformações em paralelo respeitando dependências."""
    in_degree = initial_in_degree.copy()
    
    # Inicializa a fila com nós de in_degree 0
    ready_nodes = deque([i for i, degree in in_degree.items() if degree == 0])
    
    start_time = time.time()
    nodes_processed = 0
    
    # Mapeia nós que estão prontos para serem submetidos
    running_futures = {} 
    
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        # Submete os nós iniciais
        while ready_nodes:
            node_id = ready_nodes.popleft()
            future = executor.submit(worker_task, node_id)
            running_futures[future] = node_id
            
        # CORREÇÃO: Iterar sobre o iterador de as_completed para coletar resultados
        for future in as_completed(running_futures):
            node_id = running_futures[future]
            try:
                # Coleta o resultado (garante que a tarefa terminou)
                future.result() 
                nodes_processed += 1
                
                # Atualiza dependências dos vizinhos do nó concluído
                for v in adj[node_id]:
                    in_degree[v] -= 1
                    if in_degree[v] == 0:
                        # Adiciona o novo nó pronto à fila de processamento
                        ready_nodes.append(v)
                        
            except Exception as exc:
                print(f'Nó {node_id} gerou exceção: {exc}')
                return 0.0, "Falha (Exceção na tarefa)"

    end_time = time.time()
    
    if nodes_processed != len(adj):
        return 0.0, "Falha (Ciclo detectado ou nós não processados)"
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
            # Evita divisão por zero, embora improvável com WORK_TIME_MEAN > 0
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