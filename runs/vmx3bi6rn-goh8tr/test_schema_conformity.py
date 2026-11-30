import json
from jsonschema import validate, ValidationError
import random

# --- 1. Esquemas Canônicos (Conceituais) ---

# Schema para Logs (JSON Schema)
CANONICAL_LOG_SCHEMA = {
    "type": "object",
    "properties": {
        "timestamp": {"type": "string", "format": "date-time"},
        "service_name": {"type": "string"},
        "log_level": {"type": "string", "enum": ["INFO", "WARN", "ERROR"]},
        "message": {"type": "string"}
    },
    "required": ["timestamp", "service_name", "log_level", "message"]
}

# Schema Conceitual para Métricas (Representação simplificada de OpenMetrics)
# Em um pipeline real, isso seria validado contra um formato específico (ex: Prometheus text format ou JSON export)
CANONICAL_METRIC_SCHEMA = {
    "type": "object",
    "properties": {
        "metric_name": {"type": "string"},
        "value": {"type": "number"},
        "labels": {"type": "object"}
    },
    "required": ["metric_name", "value"]
}

# Schema Conceitual para Traces (Representação simplificada de OpenTelemetry Span)
CANONICAL_TRACE_SCHEMA = {
    "type": "object",
    "properties": {
        "trace_id": {"type": "string"},
        "span_id": {"type": "string"},
        "parent_id": {"type": "string", "nullable": True},
        "operation_name": {"type": "string"}
    },
    "required": ["trace_id", "span_id", "operation_name"]
}

# --- 2. Simulação de 10 Serviços Heterogêneos ---
NUM_SERVICES = 10
services = [f"service-{i}" for i in range(1, NUM_SERVICES + 1)]

# Gerador de eventos (simula conformidade aleatória para testar a taxa)
def generate_event(service_name, event_type):
    timestamp = "2024-01-01T12:00:00Z"
    if event_type == "LOG":
        # 90% de chance de ser conforme
        if random.random() < 0.9:
            return {
                "timestamp": timestamp,
                "service_name": service_name,
                "log_level": random.choice(["INFO", "WARN", "ERROR"]),
                "message": f"Log event from {service_name}"
            }
        else: # 10% de chance de falhar (ex: nível inválido)
            return {
                "timestamp": timestamp,
                "service_name": service_name,
                "log_level": "INVALID_LEVEL", # Viola enum
                "message": f"Bad log event from {service_name}"
            }
    elif event_type == "METRIC":
        # 95% de chance de ser conforme
        if random.random() < 0.95:
            return {"metric_name": f"{service_name}_requests", "value": random.uniform(1, 100), "labels": {"env": "prod"}}
        else: # 5% de chance de falhar (ex: falta valor)
            return {"metric_name": f"{service_name}_requests", "labels": {"env": "prod"}}
    elif event_type == "TRACE":
        # 98% de chance de ser conforme
        if random.random() < 0.98:
            return {"trace_id": f"t{random.randint(1000, 9999)}", "span_id": f"s{random.randint(100, 999)}", "operation_name": f"op_{service_name}"}
        else: # 2% de chance de falhar (ex: falta trace_id)
            return {"span_id": f"s{random.randint(100, 999)}", "operation_name": f"op_{service_name}"}
    return {}

# --- 3. Função de Validação ---
def check_conformity(data, schema, service_id):
    try:
        validate(instance=data, schema=schema)
        return True
    except ValidationError:
        return False

# --- 4. Execução e Cálculo ---
all_events = []
total_events = 0
valid_events = 0

# Simular 10 serviços, cada um gerando 1 evento de cada tipo (30 eventos no total)
for service in services:
    # Log Event
    log_event = generate_event(service, "LOG")
    all_events.append(log_event)
    total_events += 1
    if check_conformity(log_event, CANONICAL_LOG_SCHEMA, f"{service} (LOG)"):
        valid_events += 1

    # Metric Event
    metric_event = generate_event(service, "METRIC")
    all_events.append(metric_event)
    total_events += 1
    if check_conformity(metric_event, CANONICAL_METRIC_SCHEMA, f"{service} (METRIC)"):
        valid_events += 1

    # Trace Event
    trace_event = generate_event(service, "TRACE")
    all_events.append(trace_event)
    total_events += 1
    if check_conformity(trace_event, CANONICAL_TRACE_SCHEMA, f"{service} (TRACE)"):
        valid_events += 1


conformity_rate = (valid_events / total_events) * 100

print(f"\n--- Resultado da Simulação de {NUM_SERVICES} Serviços ---")
print(f"Total de eventos testados (3 tipos * {NUM_SERVICES}): {total_events}")
print(f"Eventos válidos: {valid_events}")
print(f"Taxa de Conformidade Alcançada: {conformity_rate:.2f}%")

# Verificação do critério de sucesso (98%)
if conformity_rate >= 98.0:
    print("🎉 Critério de Sucesso (98%) atingido na simulação.")
else:
    print("⚠️ Critério de Sucesso (98%) NÃO atingido na simulação.")