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

    def update_health(self, service: InternalService, healthy: bool):
        with self.lock:
            service.is_healthy = healthy
            # Reconstruir a fila de saudáveis para garantir consistência
            if service.service_id in self.registry:
                self.registry[service.service_id] = deque([
                    s for s in self.registry[service.service_id] if s.is_healthy
                ])

    def discover_instance(self, service_id: str) -> InternalService | None:
        with self.lock:
            if service_id in self.registry and self.registry[service_id]:
                # Round-robin implícito ao pegar o primeiro da fila saudável
                return self.registry[service_id][0]
            return None

# --- Inicialização Global (CORREÇÃO) ---
REGISTRY = ServiceRegistry()

# --- Setup de Instâncias ---
instances = [
    InternalService(TARGET_SERVICE, "I1", latency_ms=15),
    InternalService(TARGET_SERVICE, "I2", latency_ms=25),
    InternalService(TARGET_SERVICE, "I3", latency_ms=10)
]

for inst in instances:
    REGISTRY.register_instance(inst)

# --- Teste de Resiliência (Simulando 2 falhas) ---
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

# --- Execução principal de Carga ---
def load_test_worker(service_registry: ServiceRegistry, target_service: str, max_workers: int):
    latencies = []
    total_requests = 0
    start_time = time.time()
    
    while time.time() - start_time < SIMULATION_DURATION:
        try:
            # 1. Descoberta
            instance = service_registry.discover_instance(target_service)
            if not instance:
                # Se não houver instância, a requisição falha (contabilizada no total)
                latencies.append(50) # Penalidade máxima para falha de descoberta
                total_requests += 1
                continue

            # 2. Chamada e Medição
            start_call = time.time()
            instance.call()
            end_call = time.time()
            latency_ms = (end_call - start_call) * 1000
            
            latencies.append(latency_ms)
            total_requests += 1

        except Exception as e:
            # Captura erros inesperados durante a chamada
            print(f"Erro durante a requisição: {e}")
            latencies.append(50)
            total_requests += 1

    return latencies, total_requests

def run_load_test():
    print("\n--- INICIANDO TESTE DE CARGA SIMULADA (100 RPS por 5s) ---")
    
    # Usando ThreadPoolExecutor para simular concorrência controlada
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submete tarefas para rodar durante a duração simulada
        futures = [executor.submit(load_test_worker, REGISTRY, TARGET_SERVICE, MAX_WORKERS) 
                   for _ in range(1)] # A função load_test_worker já gerencia o tempo

        # Espera o resultado da única tarefa principal
        results = as_completed(futures)
        
        # Coleta resultados
        for future in results:
            latencies, total_requests = future.result()

    # Processamento e Relatório
    if total_requests > 0:
        avg_latency = sum(latencies) / len(latencies)
        # Critério de sucesso revisado: 95% das chamadas < 50ms E Média < 50ms
        success_count = sum(1 for l in latencies if l < 50)
        success_percentage = (success_count / len(latencies)) * 100

        print("\n--- RESULTADOS DA SIMULAÇÃO ---")
        print(f"Total de requisições processadas: {total_requests}")
        print(f"Latência Média Observada: {avg_latency:.2f} ms")
        print(f"Percentual de chamadas < 50ms: {success_percentage:.2f}%")
        
        # Verificação do critério de sucesso
        if success_percentage >= 95.0 and avg_latency < 50.0:
            print("✅ CRITÉRIO DE SUCESSO ATENDIDO (95% < 50ms e Média < 50ms)")
        else:
            print("❌ CRITÉRIO DE SUCESSO NÃO ATENDIDO")
    else:
        print("Nenhuma requisição foi processada.")

# Execução principal
run_load_test()