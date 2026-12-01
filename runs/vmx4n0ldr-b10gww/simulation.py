import time
import random
import json
from collections import deque
import threading

NUM_INSTANCES = 5
TOTAL_REQUESTS = 1000
SIMULATION_DURATION = 10 # segundos para atingir 1000 req/s (100 req/s/s)

# Estrutura de dados para o balanceador: (id, current_connections)
instances = {i: {'connections': 0, 'latencies': deque(maxlen=100)} for i in range(NUM_INSTANCES)}
lock = threading.Lock()
metrics_log = []

def process_request(instance_id):
    """Simula o processamento de uma requisição com latência variável."""
    # Latência base de 50ms, com variação de +/- 10ms
    latency = 50 + random.uniform(-10, 10) / 1000.0
    time.sleep(latency)
    return latency

def least_connections_balancer():
    """Algoritmo Least Connections: escolhe a instância com menos conexões ativas."""
    with lock:
        # Encontra a instância com o menor número de conexões
        least_loaded_id = min(instances, key=lambda k: instances[k]['connections'])
        return least_loaded_id

def worker():
    """Thread que simula a chegada e processamento de requisições."""
    start_time = time.time()
    request_count = 0
    
    while time.time() - start_time < SIMULATION_DURATION and request_count < TOTAL_REQUESTS:
        # 1. Balanceamento
        instance_id = least_connections_balancer()
        
        with lock:
            instances[instance_id]['connections'] += 1
        
        # 2. Processamento (fora do lock para simular I/O)
        latency = process_request(instance_id)
        
        with lock:
            instances[instance_id]['connections'] -= 1
            instances[instance_id]['latencies'].append(latency)
            
            # 3. Logging de métricas
            metrics_log.append({
                "instance_id": instance_id,
                "latency": latency,
                "connections_at_end": instances[instance_id]['connections']
            })
            request_count += 1
            
        # Pequeno delay para simular taxa de chegada (1000 req/10s = 100 req/s)
        time.sleep(1/100) 

if __name__ == "__main__":
    print(f"Iniciando simulação com {NUM_INSTANCES} instâncias e {TOTAL_REQUESTS} requisições em {SIMULATION_DURATION}s.")
    
    threads = []
    # Usamos um único worker thread para controlar a taxa de chegada de forma mais precisa
    t = threading.Thread(target=worker)
    threads.append(t)
    t.start()
    t.join()

    print("\n--- Resultados Finais ---")
    
    # 1. Cálculo das métricas globais
    all_latencies = [m['latency'] for m in metrics_log]
    if not all_latencies:
        print("Nenhuma requisição processada.")
    else:
        avg_global_latency = sum(all_latencies) / len(all_latencies)
        
        # 2. Cálculo da variação de latência por instância
        instance_latencies = {}
        for i in range(NUM_INSTANCES):
            latencies = list(instances[i]['latencies'])
            if latencies:
                avg_instance_latency = sum(latencies) / len(latencies)
                instance_latencies[i] = avg_instance_latency
        
        # 3. Verificação do Critério de Sucesso
        instance_avg_latencies = list(instance_latencies.values())
        if instance_avg_latencies:
            max_instance_latency = max(instance_avg_latencies)
            min_instance_latency = min(instance_avg_latencies)
            
            # Critério: Variação <= 10% do tempo médio global
            # Reinterpretação do critério revisado: (Max - Min) / Avg_Global <= 0.10
            variation_percent = ((max_instance_latency - min_instance_latency) / avg_global_latency) * 100
            
            print(f"Latência Média Global: {avg_global_latency:.4f}s")
            print(f"Latências Médias por Instância: {instance_latencies}")
            print(f"Variação Máx/Mín (Instância): {variation_percent:.2f}%")
            
            if variation_percent <= 10.0:
                print("✅ CRITÉRIO DE SUCESSO ATINGIDO: Variação <= 10%.")
            else:
                print("❌ CRITÉRIO DE SUCESSO FALHOU: Variação > 10%.")

        # 4. Log em JSON
        final_metrics = {
            "total_requests": TOTAL_REQUESTS,
            "instances": {
                i: {
                    "avg_latency": sum(instances[i]['latencies']) / len(instances[i]['latencies']) if instances[i]['latencies'] else 0,
                    "total_connections_handled": len(instances[i]['latencies']),
                    "final_connections": instances[i]['connections']
                } for i in range(NUM_INSTANCES)
            },
            "global_avg_latency": avg_global_latency if 'avg_global_latency' in locals() else 0
        }
        print("\n--- Métrica JSON (Exemplo) ---")
        print(json.dumps(final_metrics, indent=2))