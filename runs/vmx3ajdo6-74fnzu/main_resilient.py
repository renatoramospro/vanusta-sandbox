import time
import random
from typing import Dict, List, Tuple

# --- Simulação de Rede e Registry Clusterizado ---
# Registry Cluster: {node_id: {service_name: [endpoints]}}
REGISTRY_NODES: Dict[str, Dict[str, List[str]]] = {
    "N1": {}, "N2": {}
}
# Estado de rede: True = Conectado, False = Particionado
NETWORK_UP = True 

def simulate_network_failure(duration: float):
    """Simula a falha de rede entre nós e clientes."""
    global NETWORK_UP
    print(f"\n[NETWORK] --- SIMULANDO FALHA DE REDE por {duration}s ---")
    NETWORK_UP = False
    time.sleep(duration)
    NETWORK_UP = True
    print("[NETWORK] --- REDE RESTAURADA ---")

def register_service(service_name: str, endpoint: str, node_id: str) -> bool:
    """Simula registro, falhando se a rede estiver fora."""
    if not NETWORK_UP:
        print(f"[REGISTRY] FALHA: Não foi possível registrar {service_name} em {node_id} (Rede fora).")
        return False
    
    if service_name not in REGISTRY_NODES[node_id]:
        REGISTRY_NODES[node_id][service_name] = []
    
    REGISTRY_NODES[node_id][service_name].append(endpoint)
    print(f"[REGISTRY] Serviço {service_name} registrado em {node_id} em {endpoint}")
    return True

def get_service_endpoints(service_name: str) -> List[str]:
    """Simula descoberta consultando todos os nós, falhando se a rede estiver fora."""
    if not NETWORK_UP:
        # Simula que o cliente não consegue alcançar nenhum nó
        return [] 
    
    # Em um ambiente real, o cliente tentaria N1, depois N2, etc.
    # Aqui, simulamos sucesso se pelo menos um nó estiver atualizado.
    for node_id in REGISTRY_NODES:
        if service_name in REGISTRY_NODES[node_id]:
            return REGISTRY_NODES[node_id][service_name]
    return []

# --- Execução do Experimento de Resiliência ---
SERVICE_NAME = "user-service"
STARTUP_ENDPOINT = "http://10.0.0.1:8080"
MAX_WAIT_S = 5.0

# 1. Startup e Registro Inicial (Sucesso)
print("--- FASE 1: REGISTRO INICIAL ---")
register_service(SERVICE_NAME, STARTUP_ENDPOINT, "N1")

# 2. Descoberta Inicial (Sucesso)
print("\n--- FASE 2: DESCOBERTA INICIAL (Esperado: Rápido) ---")
start_time_initial = time.time()
while time.time() - start_time_initial < 1.0: # Espera curto para garantir registro
    endpoints = get_service_endpoints(SERVICE_NAME)
    if endpoints:
        print(f"[CLIENTE] Sucesso Inicial! Endpoints: {endpoints} em {time.time() - start_time_initial:.2f}s")
        break
    time.sleep(0.1)

# 3. Simular Falha de Rede (O serviço continua rodando, mas o Registry fica inacessível)
simulate_network_failure(2.0)

# 4. Tentativa de Descoberta Durante a Falha (Esperado: Falha)
print("\n--- FASE 3: DESCOBERTA DURANTE FALHA (Esperado: Falha) ---")
start_time_fail = time.time()
while time.time() - start_time_fail < 2.5: # Espera um pouco mais que a falha
    endpoints = get_service_endpoints(SERVICE_NAME)
    if endpoints:
        print(f"[CLIENTE] ERRO: Descoberta inesperada durante falha em {time.time() - start_time_fail:.2f}s")
        break
    time.sleep(0.5)
else:
    print("[CLIENTE] Falha esperada: Não encontrou endpoints durante a falha de rede.")


# 5. Restauração da Rede e Medição de Recuperação (Critério: <= 5s)
print("\n--- FASE 4: RECUPERAÇÃO E DESCOBERTA (Critério: <= 5s) ---")
start_time_recovery = time.time()
recovery_success = False
while time.time() - start_time_recovery < MAX_WAIT_S:
    endpoints = get_service_endpoints(SERVICE_NAME)
    if endpoints:
        recovery_success = True
        recovery_time = time.time() - start_time_recovery
        print(f"[CLIENTE] RECUPERAÇÃO SUCESSO! Endpoints: {endpoints} em {recovery_time:.2f}s")
        break
    time.sleep(0.5)

# 6. Verificação Final do Critério
if recovery_success and (time.time() - start_time_recovery) <= MAX_WAIT_S:
    print("\n[VEREDITO FINAL] CRITÉRIO DE RESILIÊNCIA ATENDIDO: Recuperação em <= 5s.")
else:
    print("\n[VEREDITO FINAL] CRITÉRIO DE RESILIÊNCIA FALHOU: Recuperação fora do limite de 5s ou não ocorreu.")

exit(0)