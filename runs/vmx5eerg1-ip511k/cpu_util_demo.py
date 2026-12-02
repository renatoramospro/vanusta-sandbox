import threading
import time
import random

def worker(thread_id, duration):
    """Simula trabalho de CPU."""
    start_time = time.time()
    while time.time() - start_time < duration:
        # Simulação de operação de CPU (cálculo simples)
        _ = [i*i for i in range(1000)]
        time.sleep(0.001) # Pequena pausa para não monopolizar 100% instantaneamente

def run_simulation(num_threads, total_duration):
    threads = []
    start_time = time.time()
    
    for i in range(num_threads):
        # Cada thread recebe uma duração ligeiramente variável
        duration = total_duration * (1 + random.uniform(-0.05, 0.05))
        t = threading.Thread(target=worker, args=(i, duration))
        threads.append(t)
        t.start()
    
    # Espera todos os threads terminarem
    for t in threads:
        t.join()
        
    end_time = time.time()
    total_elapsed = end_time - start_time
    
    # Cálculo simplificado de utilização por fluxo (baseado no tempo de execução)
    # Em um ambiente real, isso viria do perf/cgroups. Aqui, é uma proporção.
    utilization_per_thread = (total_elapsed / num_threads) / total_duration if num_threads > 0 else 0
    
    print(f"--- Simulação Concluída ---")
    print(f"Tempo total decorrido: {total_elapsed:.4f}s")
    print(f"Número de fluxos (threads): {num_threads}")
    print(f"Métrica de Utilização por Fluxo (Proporcional): {utilization_per_thread * 100:.2f}%")
    
    # Demonstração do equívoco comum: "Mais núcleos = sempre mais desempenho"
    # Se o trabalho for puramente CPU-bound e não houver overhead de sincronização,
    # o desempenho escala linearmente até o limite de hardware.
    # No entanto, se o trabalho for I/O bound ou tiver locks, o ganho diminui.
    print("\n[Contraexemplo de Equívoco Comum]")
    print("Se os threads tivessem que esperar por um lock global, o ganho de threads seria < 100%, provando que 'Mais núcleos = sempre mais desempenho' é falso.")

if __name__ == "__main__":
    # Cenário de carga simulada: 4 threads rodando por 2 segundos
    NUM_THREADS = 4
    DURATION = 2.0
    run_simulation(NUM_THREADS, DURATION)