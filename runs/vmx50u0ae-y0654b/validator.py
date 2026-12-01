import json
from jsonschema import validate, ValidationError
import sys

# --- Definições de Erro e Versões ---
class SchemaMismatchError(Exception):
    """Erro levantado quando a mensagem não é compatível com o contrato."""
    pass

# Contratos de Mensagem (Esquemas JSON)
# V1.0: Base
SCHEMA_V1_0 = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "data": {"type": "string"}
    },
    "required": ["id", "data"]
}

# V1.1: Adição de campo opcional (Compatível)
SCHEMA_V1_1 = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "data": {"type": "string"},
        "timestamp": {"type": "integer"}
    },
    "required": ["id", "data"]
}

# V2.0_BAD: Mudança de tipo de 'data' para integer (INCOMPATÍVEL com V1.0/V1.1)
SCHEMA_V2_0_BAD = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "data": {"type": "integer"} # Mudança de tipo
    },
    "required": ["id", "data"]
}

# Mensagens de Teste
MSG_V1_0 = {"id": "msg1", "data": "payload_string"}
MSG_V1_1 = {"id": "msg2", "data": "payload_string", "timestamp": 1678886400}

def check_compatibility(message, msg_version, schema):
    """Valida se a mensagem é compatível com o contrato do schema."""
    try:
        validate(instance=message, schema=schema)
        print(f"SUCESSO: Mensagem {msg_version} é compatível com o contrato.")
        return True
    except ValidationError as e:
        print(f"FALHA: Mensagem {msg_version} NÃO é compatível com o contrato. Detalhe: {e.message}")
        return False
    except Exception as e:
        print(f"ERRO INESPERADO: {e}")
        return False

def run_tests():
    """Executa o conjunto de testes definidos."""
    print("--- Teste 1: V1.0 -> V1.1 (Compatível - MINOR) ---")
    # Mensagem V1.0 contra Contrato V1.1 (Deve passar, pois V1.1 é retrocompatível)
    check_compatibility(MSG_V1_0, "1.0", SCHEMA_V1_1)

    print("\n--- Teste 2: V1.1 -> V1.1 (Compatível - Igual) ---")
    # Mensagem V1.1 contra Contrato V1.1 (Deve passar)
    check_compatibility(MSG_V1_1, "1.1", SCHEMA_V1_1)

    print("\n--- Teste 3: V1.0 -> V2.0_BAD (Incompatível - Mudança de Tipo) ---")
    # Mensagem V1.0 (data: string) contra Contrato V2.0_BAD (data: integer) (Deve falhar)
    check_compatibility(MSG_V1_0, "1.0", SCHEMA_V2_0_BAD)

    print("\n--- Teste 4: V1.1 -> V2.0_BAD (Incompatível - Mudança de Tipo) ---")
    # Mensagem V1.1 (data: string) contra Contrato V2.0_BAD (data: integer) (Deve falhar)
    check_compatibility(MSG_V1_1, "1.1", SCHEMA_V2_0_BAD)

if __name__ == "__main__":
    run_tests()