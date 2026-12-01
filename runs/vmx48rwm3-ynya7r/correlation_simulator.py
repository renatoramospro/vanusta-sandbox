import uuid
import time

# Simulação de dados heterogêneos com IDs de correlação
def generate_trace_event(service, latency):
    return {
        "type": "trace",
        "trace_id": str(uuid.uuid4()),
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

def correlate_events(events):
    """Simula o motor de correlação baseado em trace_id."""
    correlation_map = {}
    for event in events:
        tid = event.get("trace_id")
        if tid:
            if tid not in correlation_map:
                correlation_map[tid] = {"traces": [], "logs": [], "metrics": []}
            
            event_type = event["type"]
            if event_type == "trace":
                correlation_map[tid]["traces"].append(event)
            elif event_type == "log":
                correlation_map[tid]["logs"].append(event)
            elif event_type == "metric":
                correlation_map[tid]["metrics"].append(event)
    
    # Contagem de cenários complexos (>= 3 tipos de dados)
    complex_scenarios = [tid for tid, data in correlation_map.items() 
                         if len(data["traces"]) > 0 and len(data["logs"]) > 0 and len(data["metrics"]) > 0]
    
    return correlation_map, len(complex_scenarios)

# --- Cenário de Falha Complexa Simulada ---
# 1. Trace (Service A)
trace1 = generate_trace_event("Service-A", 150)
# 2. Log (Service A) correlacionado
log1 = generate_log_event("Service-A", "DB connection timeout detected.", trace1["trace_id"])
# 3. Metric (Service A) correlacionada
metric1 = generate_metric_event("Service-A", 0.95, trace1["trace_id"])

# Cenário simples (apenas 2 tipos de dados)
trace2 = generate_trace_event("Service-B", 50)
log2 = generate_log_event("Service-B", "Request processed successfully.", trace2["trace_id"])
metric2 = None # Ausente

all_events = [trace1, log1, metric1, trace2, log2]

# Execução
correlation_results, complex_count = correlate_events(all_events)

# Verificação do Critério de Sucesso (simulado)
# Esperamos 1 cenário complexo (trace1/log1/metric1)
assert complex_count == 1, f"Falha na contagem de cenários complexos. Esperado 1, obtido {complex_count}"
print(f"Sucesso na simulação de correlação. Cenários complexos identificados: {complex_count}")
print("Estrutura de correlação para o cenário complexo (Trace ID: {})".format(list(correlation_results.keys())[0]))