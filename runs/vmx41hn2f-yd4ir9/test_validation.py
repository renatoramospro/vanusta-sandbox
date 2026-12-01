import pytest
from jsonschema import validate, ValidationError
import json

# --- 1. Schema Corrigido com IF/THEN/ELSE (Validação Condicional Semântica) ---
CORRECTED_SCHEMA = {
    "type": "object",
    "properties": {
        "schema_version": {"type": "string"},
        "timestamp_utc": {"type": "string", "format": "date-time"},
        "service_name": {"type": "string"},
        "environment": {"type": "string", "enum": ["dev", "staging", "prod"]},
        "trace_id": {"type": ["string", "null"]},
        "span_id": {"type": ["string", "null"]},
        "telemetry_type": {"type": "string", "enum": ["log", "metric", "trace"]},
        "payload": {"type": "object"}
    },
    "required": ["schema_version", "timestamp_utc", "service_name", "environment", "telemetry_type", "payload"],
    # Lógica condicional: Se telemetry_type for X, payload deve ser Y
    "if": {
        "properties": {"telemetry_type": {"const": "log"}}
    },
    "then": {
        "properties": {
            "payload": {
                "type": "object",
                "properties": {
                    "level": {"type": "string", "enum": ["INFO", "WARN", "ERROR"]},
                    "message": {"type": "string"},
                    "error_code": {"type": ["integer", "null"]}
                },
                "required": ["level", "message"]
            }
        }
    },
    "else": {
        # Se não for log, deve ser metric OU trace
        "oneOf": [
            {
                "properties": {
                    "payload": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "value": {"type": "number"},
                            "tags": {"type": "object", "additionalProperties": {"type": "string"}}
                        },
                        "required": ["name", "value"]
                    }
                }
            },
            {
                "properties": {
                    "payload": {
                        "type": "object",
                        "properties": {
                            "operation_name": {"type": "string"},
                            "duration_ms": {"type": "integer"}
                        },
                        "required": ["operation_name", "duration_ms"]
                    }
                }
            }
        ]
    }
}

# --- 2. Cenários de Teste ---

# Caso Adversarial: telemetry_type="log", mas payload é estruturado como metric
ADVERSARIAL_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:00:00Z",
    "service_name": "auth-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"name": "cpu_usage", "value": 0.8, "tags": {"host": "a1"}} # Estrutura de Métrica
}

# Caso Semanticamente INVÁLIDO (Log sem 'message')
INVALID_LOG_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:01:00Z",
    "service_name": "auth-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"level": "ERROR"} # Falta 'message'
}

# Caso Semanticamente VÁLIDO (Log completo)
VALID_LOG_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:02:00Z",
    "service_name": "auth-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"level": "ERROR", "message": "Token expired", "error_code": 401}
}

# Caso VÁLIDO (Métrica completa)
VALID_METRIC_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:03:00Z",
    "service_name": "payment-service",
    "environment": "dev",
    "telemetry_type": "metric",
    "payload": {"name": "payment_latency_ms", "value": 145.2, "tags": {"currency": "BRL"}}
}

def test_validation(data, description):
    print(f"\n--- Teste: {description} ---")
    try:
        validate(instance=data, schema=CORRECTED_SCHEMA)
        print(f"✅ SUCESSO: {description} é válido conforme o schema corrigido.")
    except ValidationError as e:
        print(f"❌ FALHA ESPERADA: {description} foi rejeitado. Motivo: {e.message}")
    except Exception as e:
        print(f"🛑 ERRO INESPERADO: {e}")

# Execução dos testes
test_validation(ADVERSARIAL_DATA, "Adversarial: Log com Payload de Métrica (DEVE FALHAR)")
test_validation(INVALID_LOG_DATA, "Log Semanticamente INVÁLIDO (Sem 'message') (DEVE FALHAR)")
test_validation(VALID_LOG_DATA, "Log Semanticamente VÁLIDO (Completo) (DEVE PASSAR)")
test_validation(VALID_METRIC_DATA, "Métrica Semanticamente VÁLIDA (DEVE PASSAR)")