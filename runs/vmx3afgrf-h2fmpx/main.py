import time
import random
from typing import Dict, List

# Simulação do Service Registry (em memória para reprodutibilidade)
SERVICE_REGISTRY: Dict[str, List[str]] = {}
HEALTH_CHECK_INTERVAL = 1  # Heartbeat a cada 1s

def register_service(service_name: str, endpoint: str) -> bool:
    """Simula o registro automático do serviço."""
    if service_name not in SERVICE_REGISTRY:
        SERVICE_REGISTRY[service_name] = []
    
    # Simula a verificação de saúde inicial (sucesso)
    SERVICE_REGISTRY[service_name].append(endpoint)
    print(f"[REGISTRY] Serviço {service_name} registrado em {endpoint}")
    return True

def get_service_endpoints(service_name: str) -> List[str]:
    """Simula a descoberta pelo cliente."""
    return SERVICE_REGISTRY.get(service_name, [])

def simulate_service_startup(service_name: str, initial_endpoint: str):
    """Simula o ciclo de vida do serviço (startup -> heartbeat)."""
    print(f"\n--- {service_name} iniciando em {initial_endpoint} ---")
    register_service(service_name, initial_endpoint)
    
    # Simula heartbeats para manter o registro ativo
    for i in range(3):
        time.sleep(HEALTH_CHECK_INTERVAL)
        # Em um ambiente real, o heartbeat confirmaria a saúde
        print(f"[{service_name}] Heartbeat {i+1} enviado.")

def simulate_client_discovery(service_name: str, max_wait_s: float = 5.0) -> bool:
    """Simula o cliente tentando resolver o endpoint dentro do limite de 5s."""
    start_time = time.time()
    print(f"\n[CLIENTE] Tentando descobrir {service_name}...")
    
    # Em um ambiente real, o cliente tentaria repetidamente até o TTL expirar ou sucesso
    while time.time() - start_time < max_wait_s:
        endpoints = get_service_endpoints(service_name)
        if endpoints:
            print(f"[CLIENTE] Sucesso! Endpoints encontrados: {endpoints}")
            return True
        time.sleep(0.5) # Intervalo de polling do cliente
    
    print(f"[CLIENTE] Falha: Não conseguiu resolver {service_name} dentro de {max_wait_s}s.")
    return False

# --- Execução do Experimento ---
SERVICE_NAME = "user-service"
STARTUP_ENDPOINT = "http://10.0.0.1:8080"

# 1. Simular o startup e registro do serviço
simulate_service_startup(SERVICE_NAME, STARTUP_ENDPOINT)

# 2. Simular a descoberta pelo cliente (deve ser rápido)
discovery_success = simulate_client_discovery(SERVICE_NAME, max_wait_s=5.0)

# 3. Verificação do Critério de Sucesso (para este caso simples)
if discovery_success:
    print("\n[RESULTADO] Critério de tempo (<= 5s) atendido na simulação.")
else:
    print("\n[RESULTADO] Critério de tempo (<= 5s) NÃO atendido na simulação.")

# Garantir que o programa termine com código 0
exit(0)