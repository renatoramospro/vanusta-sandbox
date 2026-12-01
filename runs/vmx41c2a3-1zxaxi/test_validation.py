import json
from jsonschema import validate, ValidationError

# O schema corrigido (simplificado para o teste, mas reflete a lógica oneOf)
CORRECTED_SCHEMA = {
  "type": "object",
  "properties": {
    "schema_version": {"type": "string"},
    "timestamp_utc": {"type": "string", "format": "date-time"},
    "service_name": {"type": "string"},
    "environment": {"type": "string", "enum": ["dev", "staging", "prod"]},
    "telemetry_type": {"type": "string", "enum": ["log", "metric", "trace"]},
    "payload": {
      "oneOf": [
        {
          "description": "Schema para Log",
          "type": "object",
          "properties": {
            "level": {"type": "string", "enum": ["INFO", "WARN", "ERROR"]},
            "message": {"type": "string"},
            "error_code": {"type": ["integer", "null"]}
          },
          "required": ["level", "message"]
        },
        {
          "description": "Schema para Metric",
          "type": "object",
          "properties": {
            "name": {"type": "string"},
            "value": {"type": "number"}
          },
          "required": ["name", "value"]
        }
      ]
    }
  },
  "required": ["schema_version", "timestamp_utc", "service_name", "environment", "telemetry_type", "payload"]
}

# 1. Caso de Teste: Semanticamente INVÁLIDO (Log sem 'message')
# Este caso falhava em ser detectado antes, pois o envelope era estruturalmente OK.
INVALID_LOG_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:00:00Z",
    "service_name": "auth-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"level": "ERROR"} # Falta 'message'
}

# 2. Caso de Teste: Semanticamente VÁLIDO (Log completo)
VALID_LOG_DATA = {
    "schema_version": "v1.0",
    "timestamp_utc": "2024-01-01T10:01:00Z",
    "service_name": "auth-service",
    "environment": "dev",
    "telemetry_type": "log",
    "payload": {"level": "ERROR", "message": "Token expired", "error_code": 401}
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
test_validation(INVALID_LOG_DATA, "Log Semanticamente INVÁLIDO (Sem 'message')")
test_validation(VALID_LOG_DATA, "Log Semanticamente VÁLIDO (Completo)")