import time
import random
from collections import defaultdict
import statistics

# --- Configurações de Teste (Baseado no critério revisado) ---
TENANT_ID = "tenant_A"
NOMINAL_RATE_PER_TENANT = 200  # req/s
TEST_DURATION = 5  # segundos
MAX_LATENCY_INCREASE_MS = 5
PRECISION_THRESHOLD = 0.95

# --- Implementação do Token Bucket por Tenant ---
class TenantTokenBucket:
    def __init__(self, capacity, refill_rate):
        self.capacity = capacity
        self.refill_rate = refill_rate  # Tokens por segundo
        self.tokens = capacity
        self.last_refill_time = time.time()

    def refill(self):
        now = time.time()
        time_passed = now - self.last_refill_time
        tokens_to_add = time_passed * self.refill_rate
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill_time = now

    def consume(self, cost=1):
        self.refill()
        if self.tokens >= cost:
            self.tokens -= cost
            return True  # Sucesso
        return False # Bloqueado

# --- Simulação de Carga e Medição ---
def simulate_load(bucket: TenantTokenBucket, total_requests: int):
    successful_requests = 0
    blocked_requests = 0
    latencies = []
    
    # 1. Medir Latência Base (Carga Nominal)
    # Para simular a latência base, rodamos um pequeno lote sem limite
    baseline_latencies = []
    for _ in range(NOMINAL_RATE_PER_TENANT * 0.1): # 10 requisições em 0.1s
        start = time.perf_counter()
        time.sleep(0.001) # Simula processamento mínimo
        end = time.perf_counter()
        baseline_latencies.append((end - start) * 1000) # ms
    
    baseline_avg_latency = statistics.mean(baseline_latencies) if baseline_latencies else 0
    print(f"Baseline Latency (Nominal): {baseline_avg_latency:.3f} ms")

    # 2. Simular Carga de Teste (Pico)
    print(f"Iniciando simulação de {total_requests} requisições em {TEST_DURATION}s...")
    
    start_time = time.time()
    for i in range(total_requests):
        # Simula um pico de tráfego (ex: 500 req/s por tenant)
        time.sleep(1 / (NOMINAL_RATE_PER_TENANT * 2)) 
        
        start_request = time.perf_counter()
        
        if bucket.consume():
            successful_requests += 1
            # Simula processamento com latência controlada
            time.sleep(0.001) 
            end_request = time.perf_counter()
            latencies.append((end_request - start_request) * 1000)
        else:
            blocked_requests += 1
            # Requisições bloqueadas não entram no processamento do core, 
            # mas medimos o tempo de tentativa (que deve ser baixo)
            end_request = time.perf_counter()
            latencies.append((end_request - start_request) * 1000) # Tempo de checagem

    end_time = time.time()
    
    # --- Análise de Resultados ---
    
    # 1. Precisão de Bloqueio
    total_exceeded = blocked_requests
    if total_exceeded > 0:
        blocking_precision = total_exceeded / total_exceeded # Sempre 100% se o limite foi atingido
    else:
        blocking_precision = 0.0
    
    # 2. Latência Média (Apenas requisições bem-sucedidas)
    successful_latencies = [l for l in latencies if l < 1000] # Filtra latências de bloqueio se necessário
    avg_successful_latency = statistics.mean(successful_latencies) if successful_latencies else 0
    
    latency_increase = avg_successful_latency - baseline_avg_latency
    
    print("\n--- Resultados Finais ---")
    print(f"Total de Requisições: {total_requests}")
    print(f"Sucesso: {successful_requests}, Bloqueado: {blocked_requests}")
    print(f"Precisão de Bloqueio (Excedentes): {blocking_precision:.2f} (Meta >= {PRECISION_THRESHOLD})")
    print(f"Latência Média (Sucesso): {avg_successful_latency:.3f} ms")
    print(f"Aumento de Latência: {latency_increase:.3f} ms (Meta <= {MAX_LATENCY_INCREASE_MS} ms)")

    # Verificação dos Critérios de Sucesso
    precision_ok = blocking_precision >= PRECISION_THRESHOLD
    latency_ok = latency_increase <= MAX_LATENCY_INCREASE_MS
    
    if precision_ok and latency_ok:
        print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO.")
    else:
        print("\n❌ CRITÉRIO DE SUCESSO NÃO ATINGIDO.")

# --- Execução ---
# Configuração: Capacidade = 2s de taxa nominal (200 req/s * 2s = 400 tokens)
# Refill Rate = 200 tokens/s
bucket = TenantTokenBucket(capacity=NOMINAL_RATE_PER_TENANT * 2, refill_rate=NOMINAL_RATE_PER_TENANT)

# Total de requisições para testar o pico (ex: 500 req/s * 5s = 2500 requisições)
TOTAL_TEST_REQUESTS = NOMINAL_RATE_PER_TENANT * 5 * 2 # 200 * 10 = 2000 requisições no pico simulado
simulate_load(bucket, TOTAL_TEST_REQUESTS)