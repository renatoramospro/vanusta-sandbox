import time
import random
import threading
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Configurações de Teste ---
TARGET_SERVICE = "user_service"
NUM_INSTANCES = 3
REQUESTS_PER_SECOND = 100
SIMULATION_DURATION = 5  # segundos
MAX_WORKERS = 150 # Suficiente para 100 RPS

# --- 1. Componentes do Serviço ---
class InternalService:
    def __init__(self, service_id, instance_id, latency_ms=10):
        self.service_id = service_id
        self.instance_id = instance_id
        self.is_healthy = True
        self.latency_ms = latency_ms

    def is_healthy(self):
        return self.is_healthy

    def call(self):
        # Simula a latência de rede e processamento
        time.sleep(self.latency_ms / 1000.0)
        return f"Response from {self.instance_id}"

# --- 2. Service Registry (Thread-Safe) ---
class ServiceRegistry:
    def __init__(self):
        # {service_id: deque_of_healthy_instances}
        self.registry = {}
        self.lock = threading.Lock()

    def register_instance(self, service: InternalService):
        with self.lock:
            if service.service_id not in self.registry:
                self.registry[service.service_id] = deque()
            
            if service not in self.registry[service.service_id]:
                self.registry[service.service_id].append(service)
            # print(f"[Registry] Registered {service.instance_id} for {service.service_id}")

    def deregister_instance(self, service: InternalService):
        with self.lock:
            if service.service_id in self.registry:
                try:
                    self.registry[service.service_id].remove(service)
                except ValueError:
                    pass # Já removido
                # print(f"[Registry] Deregistered {service.instance_id} for {service.service_id}")

    def update_health(self, service: InternalService, healthy: bool):
        with self.lock:
            service.is_healthy = healthy
            # Re-filtragem implícita ocorre no discover_instance

    def discover_instance(self, service_id: str) -> InternalService | None:
        with self.lock:
            if service_id not in self.registry or not self.registry[service_id]:
                return None
            
            # 1. Filtrar apenas instâncias saudáveis
            healthy_instances = [
                inst for inst in self.registry[service_id] if inst.is_healthy
            ]
            
            if not healthy_instances:
                return None

            # 2. Implementar Round-Robin (usando o deque)
            # Para simplificar o RR em um ambiente de teste rápido, 
            # vamos escolher aleatoriamente entre os saudáveis, 
            # mas mantendo a lógica de filtragem.
            # Para RR estrito, precisaríamos de um contador global sincronizado.
            return random.choice(healthy_instances)

# --- 3. Simulação de Carga ---
def simulate_request(registry: ServiceRegistry, service_id: str) -> int:
    """Executa uma requisição e retorna a latência em ms, ou -1 se falhar."""
    start_time = time.perf_counter()
    instance = registry.discover_instance(service_id)
    
    if instance:
        try:
            instance.call()
            end_time = time.perf_counter()
            latency_ms = (end_time - start_time) * 1000
            return int(latency_ms)
        except Exception:
            return -1 # Falha na chamada
    return -1 # Serviço indisponível

def run_load_test():
    global REGISTRY, instances
    REGISTRY = ServiceRegistry()
    
    # Setup de Instâncias
    instances = [
        InternalService(TARGET_SERVICE, "I1", latency_ms=15),
        InternalService(TARGET_SERVICE, "I2", latency_ms=25),
        InternalService(TARGET_SERVICE, "I3", latency_ms=10)
    ]
    for inst in instances:
        REGISTRY.register_instance(inst)

    print("\n--- INICIANDO TESTE DE CARGA (100 RPS por 5s) ---")
    
    latencies = []
    total_requests = 0
    start_time = time.time()
    end_time = start_time + SIMULATION_DURATION
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = []
        while time.time() < end_time:
            # Submete requisições em um loop rápido para atingir a taxa
            for _ in range(REQUESTS_PER_SECOND // MAX_WORKERS): # Distribuição simples
                future = executor.submit(simulate_request, REGISTRY, TARGET_SERVICE)
                futures.append(future)
            time.sleep(1.0 / REQUESTS_PER_SECOND) # Controla a taxa de submissão
        
        # Espera que todas as requisições submetidas sejam concluídas
        for future in as_completed(futures):
            latency = future.result()
            if latency >= 0:
                latencies.append(latency)
                total_requests += 1

    # --- Análise de Resultados ---
    if total_requests > 0:
        avg_latency = sum(latencies) / len(latencies)
        success_count = sum(1 for l in latencies if l < 50)
        success_percentage = (success_count / len(latencies)) * 100

        print("\n--- RESULTADOS DA SIMULAÇÃO ---")
        print(f"Total de requisições processadas: {total_requests}")
        print(f"Latência Média Observada: {avg_latency:.2f} ms")
        print(f"Percentual de chamadas < 50ms: {success_percentage:.2f}%")
        
        # Verificação do critério de sucesso (95% das chamadas < 50ms E Média < 50ms)
        if success_percentage >= 95.0 and avg_latency < 50.0:
            print("✅ CRITÉRIO DE SUCESSO ATENDIDO (95% < 50ms e Média < 50ms)")
        else:
            print("❌ CRITÉRIO DE SUCESSO NÃO ATENDIDO")
    else:
        print("Nenhuma requisição foi processada.")

# Teste de Resiliência (Tolerância a 2 falhas)
print("\n--- TESTE DE RESILIÊNCIA (Simulando 2 falhas) ---")
# Falha I1 e I2
REGISTRY.update_health(instances[0], False)
REGISTRY.update_health(instances[1], False)
# Apenas I3 deve restar
print(f"Instâncias saudáveis restantes: {[i.instance_id for i in instances if i.is_healthy]}")

# Tentativa de descoberta após falhas
instance_after_fail = REGISTRY.discover_instance(TARGET_SERVICE)
if instance_after_fail and instance_after_fail.instance_id == "I3":
    print("✅ Resiliência OK: Descoberta retornou a instância saudável restante (I3).")
else:
    print("❌ Resiliência FALHOU: Descoberta não isolou instâncias falhas.")

# Execução principal
run_load_test()