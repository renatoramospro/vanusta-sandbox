import json
from jsonschema import validate, ValidationError

# 1. Definição do Esquema (Conforme escopo definido)
# Mensagem esperada: deve ter 'id' (string) e 'payload' (object com 'data' string)
MESSAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "payload": {
            "type": "object",
            "properties": {
                "data": {"type": "string"}
            },
            "required": ["data"]
        }
    },
    "required": ["id", "payload"]
}

def validate_message(message: dict, schema: dict) -> bool:
    """Valida a mensagem contra o esquema fornecido."""
    try:
        validate(instance=message, schema=schema)
        return True
    except ValidationError as e:
        print(f"❌ VALIDAÇÃO FALHOU: Mensagem não conforme. Erro: {e.message}")
        return False

# 2. Casos de Teste
# Caso Válido
valid_message = {
    "id": "msg-123",
    "payload": {"data": "dados seguros"}
}

# Caso Inválido 1: Falta campo obrigatório 'payload'
invalid_message_missing_field = {
    "id": "msg-456"
}

# Caso Inválido 2: Tipo incorreto (id deve ser string, mas é int)
invalid_message_wrong_type = {
    "id": 999,
    "payload": {"data": "dados seguros"}
}

print("--- Testando Mensagem Válida ---")
is_valid = validate_message(valid_message, MESSAGE_SCHEMA)
print(f"Resultado Válido: {'ACEITA' if is_valid else 'REJEITADA'}\n")

print("--- Testando Mensagem Inválida (Falta Campo) ---")
is_valid = validate_message(invalid_message_missing_field, MESSAGE_SCHEMA)
print(f"Resultado Inválido 1: {'ACEITA' if is_valid else 'REJEITADA'}\n")

print("--- Testando Mensagem Inválida (Tipo Errado) ---")
is_valid = validate_message(invalid_message_wrong_type, MESSAGE_SCHEMA)
print(f"Resultado Inválido 2: {'ACEITA' if is_valid else 'REJEITADA'}\n")