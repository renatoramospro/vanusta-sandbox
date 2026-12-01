import json
import time
import random
from typing import List, Dict, Any

# Simulação de configuração (substituiria appsettings.json)
CONFIG = {
    "dependencies": [
        {"name": "ServiceA", "url": "http://localhost:8001"},
        {"name": "ServiceB", "url": "http://localhost:8002"},
        {"name": "ServiceC", "url": "http://localhost:8003"},
        {"name": "ServiceD", "url": "http://localhost:8004"},
        {"name": "ServiceE", "url": "http://localhost:8005"},
        {"name": "ServiceF", "url": "http://localhost:8006"},
        {"name": "ServiceG", "url": "http://localhost:8007"},
    ]
}

TIMEOUT_MS = 100
SUCCESS_THRESHOLD = 0.95

def check_service_health(service: Dict[str, str]) -> Dict[str, Any]:
    """
    Simula a chamada HTTP para um serviço, medindo tempo e status.
    Simula falhas para testes concretos.
    """
    service_name = service['name']
    url = service['url']
    
    # Simulação de comportamento:
    # 1. 20% de chance de falha total (timeout/erro de rede)
    if random.random() < 0.2:
        return {
            "name": service_name,
            "status": "DOWN",
            "reason": "Simulated Network Error/Timeout",
            "latency_ms": -1
        }
    
    # 2. 10% de chance de resposta lenta (> 100ms)
    elif random.random() < 0.1:
        latency = random.uniform(101, 300)
        return {
            "name": service_name,
            "status": "DOWN",
            "reason": f"Latency {latency:.2f}ms > {TIMEOUT_MS}ms",
            "latency_ms": latency
        }
    
    # 3. 5% de chance de falha HTTP (>= 400)
    elif random.random() < 0.05:
        return {
            "name": service_name,
            "status": "DOWN",
            "reason": "Simulated HTTP Error (e.g., 500)",
            "latency_ms": random.uniform(10, 50)
        }
    
    # 4. Sucesso (2xx e < 100ms)
    else:
        latency = random.uniform(1, 99)
        return {
            "name": service_name,
            "status": "UP",
            "reason": "OK",
            "latency_ms": latency
        }

def run_health_check(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Executa o health check para todas as dependências e calcula a métrica de 95%.
    """
    dependencies = config.get("dependencies", [])
    results = []
    
    for service in dependencies:
        results.append(check_service_health(service))
        
    total_services = len(dependencies)
    healthy_count = sum(1 for r in results if r['status'] == 'UP')
    
    # Cálculo da métrica de 95%
    success_ratio = healthy_count / total_services if total_services > 0 else 0
    
    is_up = success_ratio >= SUCCESS_THRESHOLD
    
    response = {
        "status": "UP" if is_up else "DOWN",
        "details": results
    }
    
    return response

# --- Teste Concreto e Contraexemplo ---
print("--- Executando Health Check (Simulação) ---")
# Rodar várias vezes para observar a probabilidade de atingir 95%
test_runs = 10
up_runs = 0

for i in range(test_runs):
    result = run_health_check(CONFIG)
    if result['status'] == 'UP':
        up_runs += 1
    # Imprime um resumo para observação
    print(f"Run {i+1}: Status={result['status']} (Healthy: {sum(1 for d in result['details'] if d['status'] == 'UP')}/{len(CONFIG['dependencies'])})")

print(f"\n--- Resumo de {test_runs} execuções: {up_runs} UP ---")

# Ataque ao Equívoco Comum: Cálculo da Métrica
# Equívoco: A métrica deve ser calculada apenas uma vez, no início.
# Correção: A métrica deve ser calculada em CADA invocação do health check.
# Demonstração: Se rodarmos apenas uma vez, o resultado é estático. Se rodarmos 10 vezes, a probabilidade de UP varia, provando que é dinâmico.
print("\n[Teste de Dinamismo] A métrica é recalculada a cada chamada, não é estática.")

# Demonstração do Critério de Sucesso (95%):
# Com 7 serviços, 95% é 6.65. Portanto, no mínimo 7 serviços (100%) devem estar UP para ser considerado UP.
# Se 6 ou menos estiverem UP, o status deve ser DOWN.
print(f"Critério de Sucesso: {SUCCESS_THRESHOLD*100}% de {len(CONFIG['dependencies'])} serviços = {SUCCESS_THRESHOLD*len(CONFIG['dependencies']):.2f} serviços saudáveis.")

# Exemplo de saída JSON conforme contrato
final_result = run_health_check(CONFIG)
print("\n--- Resultado Final (JSON Contratual) ---")
print(json.dumps(final_result, indent=2))