import json
from jsonschema import validate, ValidationError

# 1. Esquema Padrão Canônico (Exemplo simplificado para Logs)
# Este esquema define o que é um "Log Normalizado" aceitável.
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

# 2. Dados de Telemetria (Simulação de 2 serviços)
# Serviço A: Conforme
log_service_a = {
    "timestamp": "2024-01-01T10:00:00Z",
    "service_name": "auth-service",
    "log_level": "INFO",
    "message": "User logged in successfully."
}

# Serviço B: Não Conforme (Falta 'log_level' e usa nível inválido)
log_service_b_invalid = {
    "timestamp": "2024-01-01T10:01:00Z",
    "service_name": "payment-service",
    "log_level": "DEBUG_CUSTOM", # Viola o enum
    # 'log_level' é obrigatório, mas vamos forçar a falha de obrigatoriedade
}
# Corrigindo B para falhar em obrigatoriedade (removendo log_level)
log_service_b_missing = {
    "timestamp": "2024-01-01T10:01:00Z",
    "service_name": "payment-service",
    "message": "Payment failed due to timeout."
}


def check_conformity(data, schema, service_id):
    try:
        validate(instance=data, schema=schema)
        print(f"✅ {service_id} (Conforme): Evento validado com sucesso.")
        return True
    except ValidationError as e:
        print(f"❌ {service_id} (Não Conforme): Falha de esquema detectada. Erro: {e.message}")
        return False
    except Exception as e:
        print(f"⚠️ {service_id} (Erro Inesperado): {e}")
        return False

# Execução do experimento
conformity_a = check_conformity(log_service_a, CANONICAL_LOG_SCHEMA, "Service A (Auth)")
conformity_b = check_conformity(log_service_b_missing, CANONICAL_LOG_SCHEMA, "Service B (Payment)")

# Cálculo da taxa de conformidade simulada
total_events = 2
valid_events = conformity_a + conformity_b
conformity_rate = (valid_events / total_events) * 100

print(f"\n--- Resultado da Simulação ---")
print(f"Total de eventos testados: {total_events}")
print(f"Eventos válidos: {valid_events}")
print(f"Taxa de Conformidade Alcançada: {conformity_rate:.1f}%")

# Verificação do critério de sucesso (simulado para este teste)
if conformity_rate >= 98.0:
    print("🎉 Critério de Sucesso (98%) atingido na simulação.")
else:
    print("⚠️ Critério de Sucesso (98%) NÃO atingido na simulação.")