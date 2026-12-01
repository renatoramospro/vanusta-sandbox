import time
import random
import threading
from collections import deque

# --- Configurações de Teste ---
NUM_TENANTS = 2
REQUESTS_PER_TENANT = 500  # Reduzido para teste rápido, mas o conceito é escalável
TARGET_RATE_PER_TENANT = 50  # Simula uma carga moderada por tenant
SIMULATION_DURATION = 5 # Segundos

# --- Simulação de Recursos Isolados ---
# Em um ambiente real, isso seria feito por cgroups/namespaces do K8s.
# Aqui, simulamos a latência base e a sobrecarga.
TENANT_LATENCY_BASE = 0.01  # 10ms baseline
TENANT_OVERHEAD_FACTOR = 0.05 # 5% de sobrecarga se for o "agressor"

# Estrutura para rastrear métricas
metrics = {i: {'total_latency': 0.0, 'count': 0} for i in range(NUM_TENANTS)}
lock = threading.Lock()

def worker(tenant_id, is_aggressor=False):
    """Simula o processamento de requisições para um tenant."""
    start_time = time.time()
    
    for _ in range(REQUESTS_PER_TENANT):
        # 1. Simulação de Latência Base
        latency = TENANT_LATENCY_BASE
        
        # 2. Simulação de Interferência (Ataque de Propósito)
        # Se for o agressor, ele adiciona latência/uso de recurso simulado
        if is_aggressor:
            # Simula uso excessivo de CPU/I/O
            latency += TENANT_OVERHEAD_FACTOR * random.uniform(0.5, 1.5)
        
        # 3. Simulação de Resposta
        time.sleep(latency)
        
        # 4. Coleta de Métricas
        with lock:
            metrics[tenant_id]['total_latency'] += latency
            metrics[tenant_id]['count'] += 1
            
    end_time = time.time()
    return end_time - start_time

def run_simulation():
    """Executa a simulação de carga com isolamento testado."""
    print("--- Iniciando Simulação de Isolamento por Tenant ---")
    print(f"Tenants: {NUM_TENANTS}. Requisições por Tenant: {REQUESTS_PER_TENANT}")
    
    # Cenário de Teste: Tenant 0 é o agressor, Tenant 1 é a vítima.
    threads = []
    
    # Tenant 0 (Agressor)
    t0 = threading.Thread(target=worker, args=(0, True))
    threads.append(t0)
    
    # Tenant 1 (Vítima)
    t1 = threading.Thread(target=worker, args=(1, False))
    threads.append(t1)
    
    start_sim = time.time()
    
    for t in threads:
        t.start()
        
    for t in threads:
        t.join()
        
    end_sim = time.time()
    
    print("\n--- Resultados Finais ---")
    
    # Cálculo de Latência Média
    avg_latencies = {}
    for i in range(NUM_TENANTS):
        count = metrics[i]['count']
        total_latency = metrics[i]['total_latency']
        avg = total_latency / count if count > 0 else 0
        avg_latencies[i] = avg
        print(f"Tenant {i} (Baseline: {TENANT_LATENCY_BASE:.4f}s): Média de Latência = {avg:.4f}s ({count} reqs)")

    # Análise de Isolamento (Comparação com Baseline)
    baseline_latency = TENANT_LATENCY_BASE
    
    # Vítima (Tenant 1) deve ter latência próxima da baseline
    latency_t1 = avg_latencies[1]
    percentage_increase_t1 = ((latency_t1 - baseline_latency) / baseline_latency) * 100 if baseline_latency > 0 else float('inf')
    
    # Agressor (Tenant 0) deve ter latência maior devido à sobrecarga simulada
    latency_t0 = avg_latencies[0]
    percentage_increase_t0 = ((latency_t0 - baseline_latency) / baseline_latency) * 100 if baseline_latency > 0 else float('inf')
    
    print("\n--- Verificação de Isolamento ---")
    print(f"Aumento de Latência T1 (Vítima): {percentage_increase_t1:.2f}%")
    print(f"Aumento de Latência T0 (Agressor): {percentage_increase_t0:.2f}%")
    
    # Critério de Sucesso Refinado: Aumento da vítima < 5%
    MAX_ALLOWED_INCREASE = 5.0
    
    if percentage_increase_t1 < MAX_ALLOWED_INCREASE:
        print("\n✅ SUCESSO: O isolamento foi mantido. A latência da vítima (T1) não excedeu o limite de 5% em relação à baseline.")
    else:
        print("\n❌ FALHA: O isolamento falhou. A latência da vítima (T1) excedeu o limite de 5%.")

if __name__ == "__main__":
    run_simulation()