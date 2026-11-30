import json
from jsonschema import validate, ValidationError

# Contrato esperado pelo Consumidor (v1)
# Espera 'user_id' e 'name'
schema_v1 = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"},
        "name": {"type": "string"}
    },
    "required": ["user_id", "name"]
}

# Contrato do Provedor (v2) - MUDANÇA BREAKING: 'name' foi removido
schema_v2_breaking = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"}
    },
    "required": ["user_id"]
}

# Função simulada de detecção de breaking change (simplificada)
# Em um sistema real, isso usaria um diff robusto (ex: OpenAPI-Diff)
def detect_breaking_change(schema_consumer, schema_provider):
    # Verifica se algum campo obrigatório do consumidor foi removido ou alterado no provedor
    required_consumer = schema_consumer.get("required", [])
    properties_provider = schema_provider.get("properties", {})
    
    for field in required_consumer:
        if field not in properties_provider:
            print(f"🚨 BREAKING CHANGE DETECTADO: Campo obrigatório '{field}' removido do provedor.")
            return True
    return False

# 1. Teste de Incompatibilidade (Simulando CI falhando)
print("--- Teste 1: Incompatibilidade (Breaking Change) ---")
is_breaking = detect_breaking_change(schema_v1, schema_v2_breaking)

if is_breaking:
    print("✅ Sucesso: O framework detectou o breaking change. O deploy DEVE ser bloqueado.")
else:
    print("❌ Falha: O framework não detectou o breaking change.")

# 2. Teste de Compatibilidade (Simulando CI passando)
print("\n--- Teste 2: Compatibilidade (Additive Change) ---")
schema_v2_compatible = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"},
        "name": {"type": "string"},
        "email": {"type": "string"} # Adição compatível
    },
    "required": ["user_id", "name"]
}
is_compatible = not detect_breaking_change(schema_v1, schema_v2_compatible)

if is_compatible:
    print("✅ Sucesso: O framework confirmou que a mudança é compatível. O deploy PODE prosseguir.")
else:
    print("❌ Falha: O framework classificou uma mudança compatível como breaking.")