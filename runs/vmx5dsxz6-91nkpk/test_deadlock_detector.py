import threading
import time
import random
from collections import defaultdict

# --- Simulação do Core e Recursos ---
# Recursos disponíveis (R1, R2)
RESOURCES = {"R1": 1, "R2": 1}
# Estado de posse de recursos: {thread_id: {resource_name: count}}
resource_allocation = defaultdict(lambda: defaultdict(int))
# Espera: {thread_id: resource_name_waited_for}
wait_for_graph = {}
# Locks para proteger o estado compartilhado
state_lock = threading.Lock()

# --- Simulação do Monitor de Deadlock (Baseado em Grafo de Recursos) ---
def detect_deadlock():
    """
    Implementa a detecção de ciclo de espera (Deadlock) usando o grafo de espera.
    Retorna True se deadlock for detectado, False caso contrário.
    """
    with state_lock:
        # Verifica se há threads esperando
        if not wait_for_graph:
            return False

        # Algoritmo de detecção de ciclo (DFS simples no grafo de espera)
        visited = set()
        recursion_stack = set()

        def dfs(node):
            visited.add(node)
            recursion_stack.add(node)

            # Encontra quem 'node' está esperando
            waited_resource = wait_for_graph.get(node)
            if waited_resource:
                # Encontra qual thread possui o recurso esperado
                waiting_for_thread = None
                for t_id, allocation in resource_allocation.items():
                    if allocation.get(waited_resource, 0) > 0 and t_id != node:
                        waiting_for_thread = t_id
                        break

                if waiting_for_thread and waiting_for_thread not in visited:
                    if dfs(waiting_for_thread):
                        return True
                elif waiting_for_thread in recursion_stack:
                    # Ciclo detectado!
                    return True

            recursion_stack.remove(node)
            return False

        # Testa todas as threads como ponto de partida
        for thread_id in wait_for_graph.keys():
            if thread_id not in visited:
                if dfs(thread_id):
                    return True
        return False

# --- Simulação da Operação Crítica ---
def critical_section(thread_id, resource_to_acquire):
    """Tenta adquirir um recurso e simula o trabalho."""
    with state_lock:
        if RESOURCES[resource_to_acquire] > 0:
            # Aquisição bem-sucedida
            RESOURCES[resource_to_acquire] -= 1
            resource_allocation[thread_id][resource_to_acquire] += 1
            wait_for_graph.pop(thread_id, None) # Remove da espera
            print(f"Thread {thread_id} adquiriu {resource_to_acquire}. Recursos restantes: {RESOURCES}")
        else:
            # Tentativa de aquisição falha -> Entra em espera
            wait_for_graph[thread_id] = resource_to_acquire
            print(f"Thread {thread_id} aguarda {resource_to_acquire}. Grafo de espera: {wait_for_graph}")

def worker(thread_id, num_operations):
    """Função executada por cada thread."""
    resources_list = list(RESOURCES.keys())
    for _ in range(num_operations):
        # 1. Escolhe um recurso para tentar adquirir
        r1 = random.choice(resources_list)
        # 2. Tenta adquirir
        critical_section(thread_id, r1)
        # 3. Simula trabalho
        time.sleep(0.001)
        # 4. Libera o recurso (simplificado para o teste)
        with state_lock:
            if resource_allocation[thread_id][r1] > 0:
                resource_allocation[thread_id][r1] -= 1
                RESOURCES[r1] += 1
                print(f"Thread {thread_id} liberou {r1}. Recursos restantes: {RESOURCES}")

# --- Teste Principal ---
def run_deadlock_test(num_threads=10, operations_per_thread=5, num_cycles=100):
    print("--- Iniciando Teste de Ausência de Deadlock ---")
    deadlock_detected = False
    
    for cycle in range(1, num_cycles + 1):
        print(f"\n===== CICLO {cycle}/{num_cycles} =====")
        
        # Resetar estado para o novo ciclo (simulando um novo cenário de concorrência)
        global RESOURCES, resource_allocation, wait_for_graph
        RESOURCES = {"R1": 1, "R2": 1}
        resource_allocation = defaultdict(lambda: defaultdict(int))
        wait_for_graph = {}
        
        threads = []
        for i in range(num_threads):
            t = threading.Thread(target=worker, args=(f"T{i}", operations_per_thread))
            threads.append(t)
            t.start()

        # Espera um tempo suficiente para que a concorrência se estabeleça
        time.sleep(0.1) 
        
        # Verificação do Monitor
        if detect_deadlock():
            print("!!! DEADLOCK DETECTADO NO CICLO ATUAL !!!")
            deadlock_detected = True
            # Termina o ciclo imediatamente se deadlock for encontrado
            for t in threads:
                t.join(timeout=0.01) # Tenta parar threads
            break
        else:
            print("Monitor: Nenhum deadlock detectado neste ciclo.")

        # Espera todas as threads do ciclo terminarem
        for t in threads:
            t.join()

    if not deadlock_detected:
        print(f"\n✅ SUCESSO: {num_cycles} ciclos executados sem deadlock detectável.")
        return True
    else:
        print("\n❌ FALHA: Deadlock foi detectado em um dos ciclos.")
        return False

if __name__ == "__main__":
    # Executa o teste conforme o critério de sucesso (100 ciclos)
    success = run_deadlock_test(num_threads=10, operations_per_thread=5, num_cycles=100)
    
    # Garante que o programa termine com código 0, mesmo em falha lógica do teste, 
    # mas o resultado observável (print) deve indicar o sucesso/falha.
    if success:
        exit(0)
    else:
        # Para fins de teste automatizado, se falhar, deve ser claro.
        exit(1)