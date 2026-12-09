import json
from jsonschema import validate, ValidationError

# 1. Definição do Esquema (Refinado para segurança: 'additionalProperties': false e 'maxLength')
MESSAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "maxLength": 50},
        "payload": {
            "type": "object",
            "properties": {
                "data": {"type": "string", "maxLength": 100}
            },
            "required": ["data"],
            "additionalProperties": False
        }
    },
    "required": ["id", "payload"],
    "additionalProperties": False # Impede campos de nível superior não definidos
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

# Caso Inválido 3: Campo Adicional (Ataque de Injeção de Campo)
invalid_message_additional_prop = {
    "id": "msg-789",
    "payload": {"data": "dados seguros", "extra_field": "malicioso"}
}

# Caso Inválido 4: Tamanho Excedido (Ataque de Buffer/Limite)
invalid_message_max_length = {
    "id": "msg-long-id-exceeding-50-chars-for-test", # Mais de 50 chars
    "payload": {"data": "a" * 101} # Mais de 100 chars
}

print("--- Testando Mensagem Válida ---")
print(f"Resultado: {'ACEITA' if validate_message(valid_message, MESSAGE_SCHEMA) else 'REJEITADA'}\n")

print("--- Testando Mensagem Inválida (Falta Campo) ---")
print(f"Resultado: {'ACEITA' if validate_message(invalid_message_missing_field, MESSAGE_SCHEMA) else 'REJEITADA'}\n")

print("--- Testando Mensagem Inválida (Tipo Errado) ---")
print(f"Resultado: {'ACEITA' if validate_message(invalid_message_wrong_type, MESSAGE_SCHEMA) else 'REJEITADA'}\n")

print("--- Testando Mensagem com Campo Adicional ---")
print(f"Resultado: {'ACEITA' if validate_message(invalid_message_additional_prop, MESSAGE_SCHEMA) else 'REJEITADA'}\n")

print("--- Testando Mensagem com Tamanho Excedido ---")
print(f"Resultado: {'ACEITA' if validate_message(invalid_message_max_length, MESSAGE_SCHEMA) else 'REJEITADA'}\n")