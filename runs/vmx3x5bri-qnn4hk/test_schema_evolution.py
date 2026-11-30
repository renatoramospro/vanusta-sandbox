import pytest
from jsonschema import validate, ValidationError

# Contrato esperado pelo Consumidor (v1)
schema_v1 = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"},
        "name": {"type": "string"}
    },
    "required": ["user_id", "name"]
}

# --- Cenários de Teste ---

# 1. Caso Comum (Adição de Campo Opcional) - Esperado: OK (Não Breaking)
schema_v2_compatible = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"},
        "name": {"type": "string"},
        "email": {"type": "string"} # Adição compatível
    },
    "required": ["user_id", "name"]
}

# 2. Caso de Borda (Mudança de Tipo) - Esperado: BREAKING
schema_v2_type_change = {
    "type": "object",
    "properties": {
        "user_id": {"type": "string"}, # MUDANÇA DE TIPO: integer -> string
        "name": {"type": "string"}
    },
    "required": ["user_id", "name"]
}

# 3. Caso Adversarial (Remoção de Campo Obrigatório) - Esperado: BREAKING
schema_v2_breaking_removal = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"}
    },
    "required": ["user_id"] # 'name' removido
}

def detect_breaking_change(schema_consumer, schema_provider):
    # Lógica robusta: verifica remoção de obrigatório E mudança de tipo para campos obrigatórios
    required_consumer = schema_consumer.get("required", [])
    properties_provider = schema_provider.get("properties", {})
    
    for field in required_consumer:
        if field not in properties_provider:
            # Remoção
            return True
        
        # Verificação de tipo (se o campo existe, mas o tipo mudou)
        consumer_type = schema_consumer["properties"][field].get("type")
        provider_type = schema_provider["properties"][field].get("type")
        
        if consumer_type != provider_type:
            # Mudança de tipo
            return True
            
    return False

# Testes Pytest
def test_additive_change_is_compatible():
    # Caso Comum: Adição de campo opcional deve ser compatível
    assert not detect_breaking_change(schema_v1, schema_v2_compatible)

def test_type_change_is_breaking():
    # Caso de Borda: Mudança de tipo obrigatório deve ser breaking
    assert detect_breaking_change(schema_v1, schema_v2_type_change)

def test_removal_of_required_field_is_breaking():
    # Caso Adversarial: Remoção de campo obrigatório deve ser breaking
    assert detect_breaking_change(schema_v1, schema_v2_breaking_removal)