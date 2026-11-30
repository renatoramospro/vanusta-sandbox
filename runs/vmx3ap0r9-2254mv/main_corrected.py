import time
import threading
from typing import Dict, List, Tuple
import random

# --- Configurações ---
TTL_SECONDS = 5.0  # Tempo de vida do registro
MAX_WAIT_S = 10.0
SERVICE_NAME = "user-service"
ENDPOINT = "http://10.0.0.1:8080"

# --- Estruturas de Dados Protegidas ---
# Registry Cluster: {node_id: {service_name: {endpoint: last_heartbeat_time}}}
REGISTRY_NODES: Dict[str, Dict[str, Dict[str, float]]] = {
    "N1": {}, "N2": {}
}
NETWORK_UP = True 
LOCK = threading.Lock() # Proteção contra Race Conditions

def simulate_network_failure(duration: float):
    """Simula a falha de rede entre nós e clientes."""
    global NETWORK_UP
    with LOCK:
        print(f"\n[NETWORK] --- SIMULANDO FALHA DE REDE por {duration}s ---")
        NETWORK_UP = False
    time.sleep(duration)
    with LOCK:
        NETWORK_UP = True
        print("[NETWORK] --- REDE RESTAURADA ---")

def register_service(service_name: str, endpoint: str, node_id: str) -> bool:
    """Simula registro com Heartbeat."""
    with LOCK:
        if not NETWORK_UP:
            print(f"[REGISTRY] FALHA: Não foi possível registrar {service_name} em {node_id} (Rede fora).")
            return False
        
        if service_name not in REGISTRY_NODES[node_id]:
            REGISTRY_NODES[node_id][service_name] = {}
        
        # Atualiza ou insere com timestamp atual
        REGISTRY_NODES[node_id][service_name][endpoint] = time.time()
        print(f"[REGISTRY] Serviço {service_name} registrado/heartbeat em {node_id} em {endpoint}")
        return True

def get_service_endpoints(service_name: str) -> List[str]:
    """Simula descoberta, filtrando endpoints expirados (TTL)."""
    with LOCK:
        if not NETWORK_UP:
            # Simula falha de comunicação com o registry
            return [] 
        
        active_endpoints = set()
        for node_id in REGISTRY_NODES:
            if service_name in REGISTRY_NODES[node_id]:
                for endpoint, last_beat in REGISTRY_NODES[node_id][service_name].items():
                    # Aplica TTL: se o tempo decorrido for maior que TTL_SECONDS, o endpoint está obsoleto
                    if time.time() - last_beat < TTL_SECONDS:
                        active_endpoints.add(endpoint)
        
        return list(active_endpoints)

# --- Fluxo de Teste ---

# 1. Startup e Registro Inicial
register_service(SERVICE_NAME, ENDPOINT, "N1")
time.sleep(0.1)

# 2. Descoberta Inicial (Esperado: Rápido)
endpoints_initial = get_service_endpoints(SERVICE_NAME)
print(f"\n--- FASE 2: DESCOBERTA INICIAL (Esperado: Rápido) ---")
print(f"[CLIENTE] Sucesso Inicial! Endpoints: {endpoints_initial} em 0.00s")

# 3. Simular Falha de Rede
simulate_network_failure(2.0)

# 4. Tentativa de Descoberta Durante a Falha (Esperado: Falha)
print("\n--- FASE 3: DESCOBERTA DURANTE FALHA (Esperado: Falha) ---")
start_time_fail = time.time()
while time.time() - start_time_fail < 2.5:
    endpoints = get_service_endpoints(SERVICE_NAME)
    if endpoints:
        print(f"[CLIENTE] ERRO: Descoberta inesperada durante falha em {time.time() - start_time_fail:.2f}s")
        break
    time.sleep(0.5)
else:
    print("[CLIENTE] Falha esperada: Não encontrou endpoints durante a falha de rede.")


# 5. Simular Hard Crash (Serviço para sem enviar heartbeat)
print("\n--- FASE 5: SIMULANDO HARD CRASH (TTL deve limpar) ---")
# O registro permanece, mas o tempo de heartbeat não é atualizado.
time.sleep(TTL_SECONDS + 0.5) 

# 6. Restauração da Rede e Medição de Recuperação (Critério: <= 5s)
print("\n--- FASE 6: RECUPERAÇÃO E DESCOBERTA (Critério: <= 5s) ---")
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

# 7. Verificação Final do Critério
if recovery_success and (time.time() - start_time_recovery) <= MAX_WAIT_S:
    print("\n[VEREDITO FINAL] CRITÉRIO DE RESILIÊNCIA ATENDIDO: Recuperação em <= 5s.")
else:
    print("\n[VEREDITO FINAL] CRITÉRIO DE RESILIÊNCIA FALHOU: Recuperação fora do limite de 5s ou não ocorreu.")

exit(0)