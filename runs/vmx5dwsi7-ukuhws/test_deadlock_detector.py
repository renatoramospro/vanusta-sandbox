import threading
import time
import random
from collections import defaultdict
import pytest

# --- Simulação do Core e Recursos (Mantido do código anterior) ---
RESOURCES = {"R1": 1, "R2": 1}
resource_allocation = defaultdict(lambda: defaultdict(int))
wait_for_graph = {}
state_lock = threading.Lock()

# --- Simulação do Monitor de Deadlock (Mantido) ---
def detect_deadlock():
    """
    Implementa a detecção de ciclo de espera (Deadlock) usando o grafo de espera.
    Retorna True se deadlock for detectado, False caso contrário.
    """
    with state_lock:
        if not wait_for_graph:
            return False

        visited = set()
        recursion_stack = set()

        def dfs(node):
            visited.add(node)
            recursion_stack.add(node)

            waited_resource = wait_for_graph.get(node)
            if waited_resource:
                waiting_for_thread = None
                for t_id, allocation in resource_allocation.items():
                    if allocation.get(waited_resource, 0) > 0 and t_id != node:
                        waiting_for_thread = t_id
                        break

                if waiting_for_thread and waiting_for_thread not in visited:
                    if dfs(waiting_for_thread):
                        return True
                elif waiting_for_thread in recursion_stack:
                    return True

            recursion_stack.remove(node)
            return False

        for thread_id in wait_for_graph.keys():
            if thread_id not in visited:
                if dfs(thread_id):
                    return True
        return False

# --- Simulação da Operação Crítica (Mantido) ---
def critical_section(thread_id, resource_to_acquire):
    """Tenta adquirir um recurso e simula o trabalho."""
    with state_lock:
        if RESOURCES[resource_to_acquire] > 0:
            RESOURCES[resource_to_acquire] -= 1
            resource_allocation[thread_id][resource_to_acquire] += 1
            wait_for_graph.pop(thread_id, None)
        else:
            wait_for_graph[thread_id] = resource_to_acquire

# --- Função Worker (Mantido) ---
def worker(thread_id, operations_per_thread):
    for _ in range(operations_per_thread):
        # Simulação de aquisição de R1 e R2 em ordem aleatória para forçar concorrência
        resource_order = random.sample(["R1", "R2"], 2)
        
        # Tenta adquirir o primeiro
        critical_section(thread_id, resource_order[0])
        
        # Pequena pausa para permitir agendamento e competição
        time.sleep(0.001) 
        
        # Tenta adquirir o segundo
        critical_section(thread_id, resource_order[1])
        
        time.sleep(0.001)

# --- Teste Automatizado (NOVO: Função pytest) ---
def test_deadlock_absence_over_cycles():
    """
    Executa 100 ciclos de concorrência e verifica a ausência de deadlock
    usando o monitor baseado em grafo de recursos.
    """
    num_threads = 10
    operations_per_thread = 5
    num_cycles = 100
    deadlock_detected = False

    for cycle in range(num_cycles):
        # Resetar estado para cada ciclo
        global RESOURCES, resource_allocation, wait_for_graph
        RESOURCES = {"R1": 1, "R2": 1}
        resource_allocation = defaultdict(lambda: defaultdict(int))
        wait_for_graph = {}

        threads = []
        for i in range(num_threads):
            t = threading.Thread(target=worker, args=(f"T{i}", operations_per_thread))
            threads.append(t)
            t.start()

        # Espera um tempo para a concorrência se estabelecer
        time.sleep(0.1) 
        
        # Verificação do Monitor
        if detect_deadlock():
            print(f"!!! DEADLOCK DETECTADO NO CICLO {cycle} !!!")
            deadlock_detected = True
            # Termina o ciclo imediatamente
            for t in threads:
                t.join(timeout=0.01)
            break
        else:
            # Espera todas as threads do ciclo terminarem
            for t in threads:
                t.join()
            
            if cycle == num_cycles - 1:
                print(f"\n✅ SUCESSO: {num_cycles} ciclos executados sem deadlock detectável.")

    # O critério de sucesso é zero detecções em 100 ciclos
    assert not deadlock_detected, "Falha: Deadlock foi detectado em um dos ciclos."

if __name__ == "__main__":
    # Este bloco é apenas para verificação local, mas o pytest deve ser usado.
    try:
        test_deadlock_absence_over_cycles()
        print("Teste executado localmente com sucesso (código 0).")
    except AssertionError as e:
        print(f"Teste falhou localmente: {e}")
        exit(1)