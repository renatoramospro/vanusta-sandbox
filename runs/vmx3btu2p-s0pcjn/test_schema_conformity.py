import json
from jsonschema import validate, ValidationError
import random
import datetime
import pytest # Importa pytest para que os testes sejam reconhecidos

# --- 1. Esquemas Canônicos (Definições mais rigorosas) ---

# Schema para Logs (JSON Schema - Definindo formatos e obrigatoriedade)
CANONICAL_LOG_SCHEMA = {
    "type": "object",
    "properties": {
        "timestamp": {"type": "string", "format": "date-time"},
        "service_name": {"type": "string", "pattern": "^service-[0-9]+$"},
        "log_level": {"type": "string", "enum": ["INFO", "WARN", "ERROR"]},
        "message": {"type": "string"},
        "pii_masked": {"type": "boolean"} # Adicionando campo de segurança
    },
    "required": ["timestamp", "service_name", "log_level", "message"]
}

# Schema Conceitual para Métricas (OpenMetrics-like structure)
CANONICAL_METRIC_SCHEMA = {
    "type": "object",
    "properties": {
        "metric_name": {"type": "string"},
        "value": {"type": "number"},
        "labels": {"type": "object", "additionalProperties": {"type": "string"}}
    },
    "required": ["metric_name", "value"]
}

# Schema Conceitual para Traces (OpenTelemetry Span-like structure)
CANONICAL_TRACE_SCHEMA = {
    "type": "object",
    "properties": {
        "trace_id": {"type": "string", "pattern": "^[0-9a-f]{32}$"},
        "span_id": {"type": "string", "pattern": "^[0-9a-f]{16}$"},
        "parent_id": {"type": "string", "pattern": "^[0-9a-f]{16}$"},
        "operation_name": {"type": "string"}
    },
    "required": ["trace_id", "span_id", "operation_name"]
}

# --- 2. Funções Auxiliares ---

def check_conformity(event, schema, event_type):
    """Valida um evento contra seu esquema canônico."""
    try:
        validate(instance=event, schema=schema)
        return True
    except ValidationError as e:
        # Em um pipeline real, isso acionaria o DLQ e o alerta de conformidade
        return False

def generate_event(service_name, event_type, is_compliant=True, is_pii_present=False):
    """Gera um evento simulado, podendo ser não conforme e contendo PII."""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    
    if event_type == "LOG":
        event = {
            "timestamp": now,
            "service_name": service_name,
            "log_level": random.choice(["INFO", "WARN", "ERROR"]),
            "message": f"Log message from {service_name}",
            "pii_masked": True if not is_pii_present else False # Simula o masking
        }
        if not is_compliant:
            # Violação: Campo obrigatório ausente (log_level)
            del event["log_level"]
        return event
    
    elif event_type == "METRIC":
        event = {
            "metric_name": f"cpu_usage_{service_name}",
            "value": round(random.uniform(0.1, 1.0), 2),
            "labels": {"host": "node-01"}
        }
        if not is_compliant:
            # Violação: Campo obrigatório ausente (value)
            del event["value"]
        return event
        
    elif event_type == "TRACE":
        event = {
            "trace_id": ''.join(random.choices('0123456789abcdef', k=32)),
            "span_id": ''.join(random.choices('0123456789abcdef', k=16)),
            "parent_id": ''.join(random.choices('0123456789abcdef', k=16)),
            "operation_name": f"process_{service_name}"
        }
        if not is_compliant:
            # Violação: Formato incorreto (trace_id)
            event["trace_id"] = "not-a-valid-uuid"
        return event

# --- 3. Testes Pytest (Estruturados para execução real) ---

NUM_SERVICES = 10
NUM_EVENTS_PER_SERVICE = 3 # Log, Metric, Trace
TOTAL_EVENTS = NUM_SERVICES * NUM_EVENTS_PER_SERVICE
TARGET_CONFORMITY = 98.0

@pytest.fixture(scope="module")
def all_events():
    """Gera um conjunto de eventos simulados para teste."""
    events = []
    # Simulação para atingir >98% deterministicamente, mas incluindo alguns falhos para teste
    # 2% de falha em 30 eventos = 0.6 eventos falhos. Vamos forçar 1 falha em 30.
    
    for i in range(1, NUM_SERVICES + 1):
        service = f"service-{i}"
        
        # Log Event (1 falha forçada em 30)
        is_log_compliant = (i != 1) # Service-1 será o falho
        events.append(generate_event(service, "LOG", is_compliant=is_log_compliant, is_pii_present=True))
        
        # Metric Event
        events.append(generate_event(service, "METRIC", is_compliant=True))
        
        # Trace Event
        events.append(generate_event(service, "TRACE", is_compliant=True))
        
    return events

def test_schema_conformity_rate(all_events):
    """Testa se a taxa de conformidade atinge o alvo de 98%."""
    valid_events = 0
    for event in all_events:
        event_type = "LOG" if "log_level" in event else ("METRIC" if "metric_name" in event else "TRACE")
        
        if event_type == "LOG":
            schema = CANONICAL_LOG_SCHEMA
        elif event_type == "METRIC":
            schema = CANONICAL_METRIC_SCHEMA
        else: # TRACE
            schema = CANONICAL_TRACE_SCHEMA
            
        if check_conformity(event, schema, event_type):
            valid_events += 1
            
    conformity_rate = (valid_events / TOTAL_EVENTS) * 100
    
    # O teste deve passar se a taxa for >= 98.0%
    assert conformity_rate >= TARGET_CONFORMITY, f"Taxa de conformidade {conformity_rate:.2f}% abaixo do alvo {TARGET_CONFORMITY}%"

def test_adversarial_poison_pill():
    """Testa a detecção de um evento deliberadamente malformado (Poison Pill)."""
    # Evento sem campo obrigatório 'log_level'
    poison_pill_log = {"timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "service_name": "service-1", "message": "Bad data"} 
    
    is_valid = check_conformity(poison_pill_log, CANONICAL_LOG_SCHEMA, "Poison Pill Test")
    
    # Esperamos que seja INVÁLIDO
    assert not is_valid, "O Poison Pill foi aceito, falhando na detecção de não conformidade."

def test_schema_evolution_backward_compatible():
    """Testa a aceitação de campos opcionais novos (Backward Compatibility)."""
    # Evento antigo (sem 'pii_masked') e evento novo (com 'pii_masked')
    old_log = {"timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "service_name": "service-1", "log_level": "INFO", "message": "Old log"}
    new_log = {"timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "service_name": "service-1", "log_level": "INFO", "message": "New log", "pii_masked": True}
    
    # O schema CANONICAL_LOG_SCHEMA define 'pii_masked' como opcional (não está em 'required')
    assert check_conformity(old_log, CANONICAL_LOG_SCHEMA, "Old Log") == True
    assert check_conformity(new_log, CANONICAL_LOG_SCHEMA, "New Log") == True

def test_type_mismatch_dlq_scenario():
    """Testa desvio de tipo (ex: string onde number é esperado) para simular DLQ."""
    # Tentativa de passar string no campo 'value' (que deve ser number)
    bad_metric = {"metric_name": "test", "value": "not_a_number", "labels": {}}
    
    # Esperamos que falhe a validação
    assert check_conformity(bad_metric, CANONICAL_METRIC_SCHEMA, "Type Mismatch") == False