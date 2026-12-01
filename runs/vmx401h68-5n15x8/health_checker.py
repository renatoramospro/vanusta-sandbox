import time
import random
import json

# Definição dos SLOs para os tipos de serviço
SLOS = {
    "REST_API": {"max_latency_ms": 200, "max_error_rate": 0.01},
    "GRPC_WORKER": {"max_latency_ms": 500, "max_error_rate": 0.001},
    "BATCH_JOB": {"max_latency_ms": 15000, "max_error_rate": 0.05} # Tempo de conclusão
}

def check_readiness(service_type: str, metrics: dict) -> dict:
    """Valida a prontidão com base nos SLOs de negócio."""
    if service_type not in SLOS:
        return {"is_ready_business": False, "reason": "Tipo de serviço desconhecido"}

    slo = SLOS[service_type]
    
    # Lógica de validação de negócio
    latency_ok = metrics.get("latency_p99_ms", float('inf')) <= slo["max_latency_ms"]
    error_ok = metrics.get("error_rate", float('inf')) <= slo["max_error_rate"]
    
    is_ready = latency_ok and error_ok
    
    return {
        "is_ready_business": is_ready,
        "status_code": 200 if is_ready else 503,
        "metrics": metrics
    }

# --- Testes ---

# 1. Caso de Sucesso (Pronto)
metrics_good = {"latency_p99_ms": 150, "error_rate": 0.001}
result_good = check_readiness("REST_API", metrics_good)

# 2. Caso de Falha de Negócio (HTTP 200, mas SLO violado) - ATACANDO O EQUÍVOCO
# O serviço retorna 200 (HTTP OK), mas a latência está acima do SLO (200ms)
metrics_slo_violated = {"latency_p99_ms": 250, "error_rate": 0.001}
result_bad_http = check_readiness("REST_API", metrics_slo_violated)

# 3. Caso de Falha Técnica (Simulação de erro de infraestrutura)
metrics_infra_fail = {"latency_p99_ms": 100, "error_rate": 0.1} # Erro rate muito alto
result_infra_fail = check_readiness("GRPC_WORKER", metrics_infra_fail)


print("--- Teste 1: Pronto (SLO OK) ---")
print(json.dumps(result_good, indent=2))
print("\n--- Teste 2: SLO Violado (HTTP 200, mas NÃO Pronto) ---")
print(json.dumps(result_bad_http, indent=2))
print("\n--- Teste 3: Falha de Negócio (SLO Erro Rate) ---")
print(json.dumps(result_infra_fail, indent=2))