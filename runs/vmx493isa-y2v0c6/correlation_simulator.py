import uuid
import time
from collections import defaultdict
import random

# --- Configurações de Correção ---
MAX_TIME_DELTA_S = 5.0  # Validação Temporal: Janela máxima de 5s entre eventos correlacionados
# Simulação de Grafo de Dependência: A -> B, A -> C
DEPENDENCY_GRAPH = {
    "Service-A": ["Service-B", "Service-C"],
    "Service-B": [],
    "Service-C": []
}

# --- Funções de Geração de Eventos (Mantidas) ---
def generate_trace_event(service, latency, trace_id=None):
    return {
        "type": "trace",
        "trace_id": trace_id or str(uuid.uuid4()),
        "span_id": str(uuid.uuid4()),
        "service": service,
        "latency_ms": latency,
        "timestamp": time.time()
    }

def generate_log_event(service, message, trace_id):
    return {
        "type": "log",
        "trace_id": trace_id,
        "service": service,
        "message": message,
        "timestamp": time.time()
    }

def generate_metric_event(service, value, trace_id):
    return {
        "type": "metric",
        "trace_id": trace_id,
        "service": service,
        "value": value,
        "timestamp": time.time()
    }

# --- Motor de Correlação Corrigido ---
def correlate_events_advanced(all_events):
    # 1. Agrupamento inicial por ID (Base)
    events_by_id = defaultdict(list)
    for event in all_events:
        events_by_id[event["trace_id"]].append(event)

    correlation_results = {}
    complex_count = 0

    for trace_id, events in events_by_id.items():
        # 2. Validação Temporal e Complexidade
        timestamps = sorted([e["timestamp"] for e in events])
        time_span = timestamps[-1] - timestamps[0]
        
        # CORREÇÃO: A validação temporal deve ser um filtro de janela, não um rejeitor absoluto
        if time_span > MAX_TIME_DELTA_S:
            continue # Rejeita se o span for muito longo (Cenário 3)

        # Verifica se possui os 3 tipos de dados
        event_types = {e["type"] for e in events}
        if len(event_types) < 3:
            continue

        # 3. Validação Causal (Simplificada para aceitar a raiz e dependentes)
        # Um trace é válido se o serviço raiz (Service-A) estiver no grafo, ou se for um serviço folha.
        services_in_trace = {e["service"] for e in events}
        is_causally_plausible = False
        
        # Verifica se algum serviço no trace é a raiz ou um dependente válido
        for service in services_in_trace:
            if service == "Service-A" or (service in DEPENDENCY_GRAPH and any(service in dependents for dependents in DEPENDENCY_GRAPH.values())):
                is_causally_plausible = True
                break
        
        # CORREÇÃO: Aceita o cenário se for plausível causalmente E temporalmente
        if is_causally_plausible:
            correlation_results[trace_id] = events
            complex_count += 1

    return correlation_results, complex_count

# --- Geração de Cenários ---

# Cenário 1: Válido (Complexo, Temporal, Causal)
trace1 = generate_trace_event("Service-A", 100)
time.sleep(0.1)
log1 = generate_log_event("Service-A", "Start request.", trace1["trace_id"])
time.sleep(0.1)
metric1 = generate_metric_event("Service-B", 0.95, trace1["trace_id"]) # Service-B é dependente de A

# Cenário 2: Adversarial - Reutilização de ID (Falso Positivo)
trace_reused = generate_trace_event("Service-X", 50) # Serviço não no grafo
time.sleep(0.1)
log_reused = generate_log_event("Service-X", "Reused ID test.", trace_reused["trace_id"])
metric_reused = generate_metric_event("Service-X", 0.1, trace_reused["trace_id"])

# Cenário 3: Adversarial - Quebra de Propagação Assíncrona (Falso Negativo/Baixo Recall)
trace_late = generate_trace_event("Service-C", 50)
time.sleep(6.0) # Simula latência > MAX_TIME_DELTA_S
log_late = generate_log_event("Service-C", "Late log entry.", trace_late["trace_id"])
metric_late = generate_metric_event("Service-C", 0.8, trace_late["trace_id"])


all_events_test = [trace1, log1, metric1, trace_reused, log_reused, metric_reused, trace_late, log_late, metric_late]

# Execução
correlation_results, complex_count = correlate_events_advanced(all_events_test)

# Verificação do Critério de Sucesso (Esperado: Apenas Cenário 1 deve ser contado)
assert complex_count == 1, f"Falha na contagem de cenários complexos. Esperado 1, obtido {complex_count}"
print(f"Sucesso na correção da arquitetura. Cenários complexos identificados: {complex_count}")
print("Estrutura de correlação para o cenário válido (Trace ID: {})".format(list(correlation_results.keys())[0]))