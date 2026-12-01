import time
import random
import threading
from collections import deque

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
            
            # Adiciona se não estiver presente (simula atualização)
            if service not in self.registry[service.service_id]:
                self.registry[service.service_id].append(service)
            print(f"[Registry] Registered {service.instance_id} for {service.service_id}")

    def deregister_instance(self, service: InternalService):
        with self.lock:
            if service.service_id in self.registry:
                try:
                    self.registry[service.service_id].remove(service)
                    print(f"[Registry] Deregistered {service.instance_id} for {service.service_id}")
                except ValueError:
                    pass # Já removido

    def update_health(self, service: InternalService, healthy: bool):
        with self.lock:
            service.is_healthy = healthy
            # Remove se falhou, para garantir que o LB não o use
            if not healthy and service in self.registry.get(service.service_id, deque()):
                self.deregister_instance(service)

    def discover_instance(self, service_id: str) -> InternalService | None:
        with self.lock:
            if service_id not in self.registry:
                return None
            
            # Filtra apenas instâncias saudáveis e usa Round-Robin (via deque)
            healthy_instances = [s for s in self.registry[service_id] if s.is_healthy]
            
            if not healthy_instances:
                return None

            # Implementação simples de RR sobre a lista filtrada
            # Nota: Em produção, o deque deve ser mantido apenas com saudáveis.
            # Aqui, garantimos que o próximo chamado seja um dos saudáveis.
            return random.choice(healthy_instances) # Simplificação para teste de latência

# --- 3. Simulação de Carga e Teste ---
REGISTRY = ServiceRegistry()
TARGET_SERVICE = "user_profile_service"
NUM_INSTANCES = 3
REQUESTS_PER_SECOND = 100
SIMULATION_DURATION = 5 # segundos

# Setup inicial: 3 instâncias saudáveis
instances = [InternalService(TARGET_SERVICE, f"I{i+1}", latency_ms=15) for i in range(NUM_INSTANCES)]
for inst in instances:
    REGISTRY.register_instance(inst)

print("\n--- INICIANDO SIMULAÇÃO DE CARGA ---")

def worker():
    start_time = time.time()
    request_count = 0
    latencies = []
    
    while time.time() - start_time < SIMULATION_DURATION:
        start_call = time.perf_counter()
        
        instance = REGISTRY.discover_instance(TARGET_SERVICE)
        
        if instance:
            response = instance.call()
            end_call = time.perf_counter()
            latency_ms = (end_call - start_call) * 1000
            latencies.append(latency_ms)
            request_count += 1
        else:
            # Simula falha de descoberta (serviço indisponível)
            pass 
        
        # Controle de taxa (Rate Limiting) para atingir 100 RPS
        time.sleep(1.0 / REQUESTS_PER_SECOND)

    return request_count, latencies

# Execução da simulação
results = worker()
total_requests, latencies = results

# --- 4. Verificação do Critério de Sucesso ---
if total_requests > 0:
    avg_latency = sum(latencies) / len(latencies)
    success_count = sum(1 for l in latencies if l < 50)
    success_percentage = (success_count / len(latencies)) * 100

    print("\n--- RESULTADOS DA SIMULAÇÃO ---")
    print(f"Total de requisições processadas: {total_requests}")
    print(f"Latência Média Observada: {avg_latency:.2f} ms")
    print(f"Percentual de chamadas < 50ms: {success_percentage:.2f}%")
    
    # Verificação do critério de sucesso (95% em média < 50ms)
    # Nota: O critério original pedia 95% *das chamadas* em < 50ms, não a média.
    # Usaremos a métrica de percentual de sucesso.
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