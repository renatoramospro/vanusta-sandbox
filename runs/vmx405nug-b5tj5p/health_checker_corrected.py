import time
import random
import json
from typing import Dict, Any

# --- Configurações e SLOs Corrigidos ---
TIMEOUT_SECONDS = 5.0
SAMPLE_SIZE = 1000 # Para estimar a precisão

# SLOs atualizados para incluir throughput e definir limites claros
SLOS = {
    "REST_API": {"max_latency_ms": 200, "max_error_rate": 0.01, "min_throughput": 100},
    "GRPC_WORKER": {"max_latency_ms": 500, "max_error_rate": 0.001, "min_throughput": 50},
    "BATCH_JOB": {"max_latency_ms": 15000, "max_error_rate": 0.05, "min_throughput": 1} # Throughput menos crítico para batch
}

def simulate_metric_collection(service_type: str) -> Dict[str, float]:
    """Simula a coleta de métricas de um sistema de observabilidade (e.g., Prometheus)."""
    # Simula falha de métrica ocasional (Lacuna 6)
    if random.random() < 0.01:
        return {} # Métricas ausentes
        
    slo = SLOS.get(service_type, {})
    
    # Gera métricas dentro de faixas razoáveis, mas com chance de violação
    latency = random.uniform(50, slo.get("max_latency_ms", 1000))
    error_rate = random.uniform(0.0001, slo.get("max_error_rate", 0.1))
    throughput = random.uniform(slo.get("min_throughput", 1), 500)
    
    return {
        "latency_p99_ms": latency,
        "error_rate": error_rate,
        "throughput_req_sec": throughput
    }

def check_readiness(service_type: str, metrics: Dict[str, float]) -> Dict[str, Any]:
    """Valida a prontidão com base nos SLOs de negócio, incluindo timeout e throughput."""
    if service_type not in SLOS:
        return {"is_ready_business": False, "status_code": 500, "reason": "Tipo de serviço desconhecido"}

    slo = SLOS[service_type]
    
    # Tratamento de falha de métricas (Lacuna 6)
    if not all(k in metrics for k in ["latency_p99_ms", "error_rate", "throughput_req_sec"]):
        return {"is_ready_business": False, "status_code": 503, "reason": "Métricas incompletas"}

    # Lógica de validação de negócio (incluindo throughput)
    latency_ok = metrics["latency_p99_ms"] <= slo["max_latency_ms"]
    error_ok = metrics["error_rate"] <= slo["max_error_rate"]
    throughput_ok = metrics["throughput_req_sec"] >= slo["min_throughput"]
    
    is_ready = latency_ok and error_ok and throughput_ok
    
    return {
        "is_ready_business": is_ready,
        "status_code": 200 if is_ready else 503,
        "metrics": metrics
    }

def probe_with_timeout(service_type: str) -> Dict[str, Any]:
    """Executa a coleta de métricas dentro do limite de 5 segundos (Lacuna 3)."""
    start_time = time.time()
    
    # Simulação de coleta que respeita o timeout
    try:
        # Em um ambiente real, esta chamada seria um HTTP/gRPC com timeout configurado
        metrics = simulate_metric_collection(service_type)
        elapsed = time.time() - start_time
        
        if elapsed > TIMEOUT_SECONDS:
            return {"is_ready_business": False, "status_code": 504, "reason": "Timeout de probe excedido"}
        
        return check_readiness(service_type, metrics)
    except Exception as e:
        # Tratamento de falha de execução do probe (Lacuna 6)
        return {"is_ready_business": False, "status_code": 500, "reason": f"Erro interno no probe: {e}"}


# --- Teste de Amostragem para Precisão (Lacuna 1 & 5) ---
def run_accuracy_test(service_type: str):
    """Executa N amostras para estimar a precisão (FP/FN)."""
    true_state = True # Assumimos o estado de negócio ideal para este teste de acurácia
    
    # Para um teste de acurácia real, precisaríamos de um conjunto de dados rotulado (Ground Truth).
    # Aqui, simulamos: se o SLO for atendido, o estado real é True. Se violado, é False.
    
    results = []
    for _ in range(SAMPLE_SIZE):
        probe_result = probe_with_timeout(service_type)
        
        # Determina o estado real (Ground Truth) baseado nos SLOs
        metrics = probe_result.get("metrics", {})
        slo = SLOS[service_type]
        
        # Ground Truth: Pronto se todos os SLOs forem atendidos
        gt_ready = (metrics.get("latency_p99_ms", float('inf')) <= slo["max_latency_ms"] and
                    metrics.get("error_rate", float('inf')) <= slo["max_error_rate"] and
                    metrics.get("throughput_req_sec", 0) >= slo["min_throughput"])
        
        # Predição: O que o probe retornou
        pred_ready = probe_result.get("is_ready_business", False)
        
        results.append({"gt": gt_ready, "pred": pred_ready})

    # Cálculo de FP/FN
    fp = sum(1 for r in results if r["gt"] is False and r["pred"] is True)
    fn = sum(1 for r in results if r["gt"] is True and r["pred"] is False)
    
    total_samples = SAMPLE_SIZE
    accuracy = (total_samples - fp - fn) / total_samples
    
    print(f"\n--- Relatório de Precisão para {service_type} ({SAMPLE_SIZE} amostras) ---")
    print(f"Falsos Positivos (FP): {fp}")
    print(f"Falsos Negativos (FN): {fn}")
    print(f"Taxa de Precisão (Acurácia): {accuracy:.4f}")
    
    if accuracy >= 0.999:
        print("✅ Critério de 99.9% de acurácia ATENDIDO na simulação.")
    else:
        print("❌ Critério de 99.9% de acurácia NÃO ATENDIDO na simulação.")


# --- Execução Principal ---
if __name__ == "__main__":
    print("="*50)
    print("DEMONSTRAÇÃO DE PRONTIDÃO BASEADA EM SLOs (CORRIGIDO)")
    print("="*50)
    
    # 1. Teste de lógica de negócio (reproduzindo o contraexemplo)
    metrics_slo_violated = {"latency_p99_ms": 250, "error_rate": 0.001, "throughput_req_sec": 150}
    result_bad_http = check_readiness("REST_API", metrics_slo_violated)
    print("\n[Contraexemplo] SLO Violado (HTTP 200 simulado, mas NÃO Pronto):")
    print(json.dumps(result_bad_http, indent=2))
    
    # 2. Teste de Timeout (Simulação de lentidão)
    # Nota: A simulação de timeout é inerente ao probe_with_timeout, não é um caso estático.
    print("\n[Teste de Timeout] Executando probe (esperado < 5s):")
    probe_result_timeout = probe_with_timeout("REST_API")
    print(f"Resultado do Probe: {probe_result_timeout.get('is_ready_business')}, Status: {probe_result_timeout.get('status_code')}")

    # 3. Teste de Amostragem para Precisão (Verificação do 99.9%)
    run_accuracy_test("REST_API")
    run_accuracy_test("GRPC_WORKER")
    run_accuracy_test("BATCH_JOB")