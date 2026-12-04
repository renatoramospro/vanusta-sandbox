import time
import random

# Simulação de componentes internos
def check_database():
    # Simula falha ocasional (1% de chance)
    if random.random() < 0.01:
        return "DOWN"
    return "UP"

def check_cache():
    # Simula falha mais rara (0.1% de chance)
    if random.random() < 0.001:
        return "DOWN"
    return "UP"

def check_external_service():
    # Simula falha muito rara (0.01% de chance)
    if random.random() < 0.0001:
        return "DOWN"
    return "UP"

def run_health_check():
    """Executa todos os sub-checks e determina o status geral."""
    checks = {
        "Database": check_database(),
        "Cache": check_cache(),
        "ExternalService": check_external_service()
    }
    
    all_up = all(status == "UP" for status in checks.values())
    
    if all_up:
        return 200, "UP", checks
    else:
        # Retorna status degradado/down se qualquer sub-check falhar
        return 503, "DEGRADED", checks

# Simulação de 1000 requisições para testar a lógica de sucesso/falha
TOTAL_REQUESTS = 1000
successful_reports = 0
failed_reports = 0

print("--- Iniciando simulação de monitoramento de saúde (1000 requisições) ---")

for i in range(TOTAL_REQUESTS):
    status_code, status_level, checks = run_health_check()
    
    # Critério de sucesso: 200 OK E todos UP
    is_successful = (status_code == 200 and status_level == "UP")
    
    if is_successful:
        successful_reports += 1
    else:
        failed_reports += 1
        # Demonstração do contraexemplo: se um sub-check falha, o status geral NÃO é UP
        if status_level != "UP":
             print(f"Exemplo de falha detectada na requisição {i}: Status {status_level}. Detalhes: {checks}")

print("\n--- Resultados da Simulação ---")
print(f"Total de Requisições: {TOTAL_REQUESTS}")
print(f"Relatórios Bem-Sucedidos (UP): {successful_reports}")
print(f"Relatórios Não Bem-Sucedidos (DOWN/DEGRADED): {failed_reports}")

success_rate = (successful_reports / TOTAL_REQUESTS) * 100
print(f"Taxa de Sucesso: {success_rate:.4f}%")

# Verificação do critério de sucesso (embora 100% seja esperado com baixa probabilidade de falha)
assert success_rate >= 99.5, "A taxa de sucesso simulada não atingiu o limiar mínimo de 99.5%"
print("Verificação de Critério de Sucesso (>= 99.5%) APROVADA.")