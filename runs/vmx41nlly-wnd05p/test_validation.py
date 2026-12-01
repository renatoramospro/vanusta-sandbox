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
                "required": ["level", "message"]
            }
        }
    },
    "else": {
        "if": {
            "properties": {"telemetry_type": {"const": "metric"}}
        },
        "then": {
            "properties": {
                "payload": {
                    "type": "object",
                    "required": ["name", "value"]
                }
            }
        },
        "else": { # Caso trace
            "properties": {
                "payload": {
                    "type": "object",
                    "required": ["duration_ms", "trace_id"]
                }
            }
        }
    }
}

# --- 2. Dados de Teste ---
# Caso ADVERSARIAL: telemetry_type="log", mas payload é de métrica (DEVE FALHAR)
ADVERSARIAL_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:03:00Z",
    "service_name": "payment-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"name": "payment_latency_ms", "value": 145.2} # Payload de métrica
}

# Caso INVÁLIDO: telemetry_type="log", mas payload sem 'message' (DEVE FALHAR)
INVALID_LOG_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:03:00Z",
    "service_name": "payment-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"level": "ERROR", "error_code": 401} # Falta 'message'
}

# Caso VÁLIDO: Log completo (DEVE PASSAR)
VALID_LOG_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:03:00Z",
    "service_name": "payment-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"level": "ERROR", "message": "Token expired", "error_code": 401}
}

# Caso VÁLIDO: Métrica completa (DEVE PASSAR)
VALID_METRIC_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:03:00Z",
    "service_name": "payment-service",
    "environment": "dev",
    "telemetry_type": "metric",
    "payload": {"name": "payment_latency_ms", "value": 145.2, "tags": {"currency": "BRL"}}
}

# --- 3. Testes Parametrizados ---
@pytest.mark.parametrize("data, description, expected_pass", [
    (ADVERSARIAL_DATA, "Adversarial: Log com Payload de Métrica (DEVE FALHAR)", False),
    (INVALID_LOG_DATA, "Log Semanticamente INVÁLIDO (Sem 'message') (DEVE FALHAR)", False),
    (VALID_LOG_DATA, "Log Semanticamente VÁLIDO (Completo) (DEVE PASSAR)", True),
    (VALID_METRIC_DATA, "Métrica Semanticamente VÁLIDA (DEVE PASSAR)", True),
])
def test_validation(data, description, expected_pass):
    print(f"\n--- Teste: {description} ---")
    try:
        validate(instance=data, schema=CORRECTED_SCHEMA)
        print(f"✅ SUCESSO: {description} é válido conforme o schema corrigido.")
        assert expected_pass is True, f"ERRO: {description} passou, mas deveria falhar."
    except ValidationError as e:
        print(f"❌ FALHA ESPERADA: {description} foi rejeitado. Motivo: {e.message}")
        assert expected_pass is False, f"ERRO: {description} falhou, mas deveria passar."
    except Exception as e:
        print(f"🛑 ERRO INESPERADO: {e}")
        pytest.fail(f"Erro inesperado durante o teste: {e}")