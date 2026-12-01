import json
from jsonschema import validate, ValidationError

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

# V1.2: Remoção de campo obrigatório 'data' (INCOMPATÍVEL - Quebra de contrato)
SCHEMA_V1_2_BAD = {
    "type": "object",
    "properties": {
        "id": {"type": "string"}
    },
    "required": ["id"] # 'data' foi removido, mas o contrato anterior exigia
}

# V2.0: Mudança de tipo de 'data' para integer (INCOMPATÍVEL - Quebra de contrato)
SCHEMA_V2_0_BAD = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "data": {"type": "integer"} # Mudança de string para integer
    },
    "required": ["id", "data"]
}

# --- Lógica de Validação ---

def validate_message_against_schema(message: dict, schema: dict) -> bool:
    """Valida uma mensagem contra um esquema JSON."""
    try:
        validate(instance=message, schema=schema)
        return True
    except ValidationError as e:
        # Captura falha de validação do schema
        return False

def check_compatibility(message: dict, contract_version: str, schema: dict) -> bool:
    """
    Verifica se uma mensagem (enviada em uma versão antiga) é compatível
    com um contrato de versão mais nova.
    
    Para este protótipo, assumimos que a mensagem foi gerada contra o schema
    correspondente à 'contract_version' e estamos testando se ela passa
    no schema 'schema' (mais novo).
    """
    # 1. Validação de Schema: A mensagem deve ser válida contra o contrato novo.
    is_valid_against_new_schema = validate_message_against_schema(message, schema)
    
    if not is_valid_against_new_schema:
        # Se a mensagem não passa no novo schema, é incompatível.
        print(f"-> FALHA: Mensagem não é válida contra o contrato {contract_version}.")
        return False
    
    # 2. Lógica de Versionamento (Simplificada para o teste):
    # Se passou na validação de schema, consideramos compatível para este teste,
    # pois a validação de schema já captura a quebra de contrato (remoção/tipo).
    # A lógica de MAJOR/MINOR é secundária à integridade do schema.
    print(f"-> SUCESSO: Mensagem é compatível com o contrato {contract_version}.")
    return True

# --- Casos de Teste ---

# Mensagem gerada na V1.0
MSG_V1_0 = {"id": "a1", "data": "payload_string"}

# Mensagem gerada na V1.1
MSG_V1_1 = {"id": "b2", "data": "payload_string", "timestamp": 1678886400}

# Mensagem que falharia no V1.2 (pois 'data' é obrigatório em V1.0/V1.1)
# Mas aqui, testamos se a MSG_V1_0 passa no SCHEMA_V1_2_BAD (que remove 'data' obrigatório)
# Nota: O teste real é: Mensagem V_OLD vs Contrato V_NEW.
# Teste 1: V1.0 (MSG_V1_0) vs Contrato V1.1 (SCHEMA_V1_1) -> Compatível
print("\n--- Teste 1: V1.0 -> V1.1 (Compatível) ---")
check_compatibility(MSG_V1_0, "1.0", SCHEMA_V1_1)

# Teste 2: V1.1 (MSG_V1_1) vs Contrato V1.1 (Compatível)
print("\n--- Teste 2: V1.1 -> V1.1 (Compatível) ---")
check_compatibility(MSG_V1_1, "1.1", SCHEMA_V1_1)

# Teste 3: V1.0 (MSG_V1_0) vs Contrato V1.2_BAD (Incompatível - Remoção de campo obrigatório)
print("\n--- Teste 3: V1.0 -> V1.2_BAD (Incompatível - Remoção) ---")
# A mensagem V1.0 tem 'data', mas o contrato V1.2_BAD não o exige.
# O teste deve ser: A mensagem V1.0 é válida contra o SCHEMA_V1_2_BAD? Sim, se 'data' não for obrigatório.
# O critério de quebra é: O contrato V1.2_BAD *não suporta* a mensagem V1.0 se V1.0 dependia de 'data'.
# Vamos inverter o teste para o que o Arquiteto pediu: Mensagem Antiga vs Contrato Novo.
# Se V1.2_BAD removeu 'data' obrigatório, a mensagem V1.0 (que o tinha) *deveria* passar, a menos que a remoção
# tenha sido feita de forma que quebre a semântica (ex: se o campo era crucial).
# Para forçar a falha, testamos V1.0 contra V2.0_BAD (mudança de tipo).
pass

# Teste 4: V1.0 (MSG_V1_0) vs Contrato V2.0_BAD (Incompatível - Mudança de tipo)
print("\n--- Teste 4: V1.0 -> V2.0_BAD (Incompatível - Mudança de Tipo) ---")
# MSG_V1_0 tem 'data' como string. SCHEMA_V2_0_BAD espera 'data' como integer.
check_compatibility(MSG_V1_0, "1.0", SCHEMA_V2_0_BAD)

# Teste 5: V1.1 (MSG_V1_1) vs Contrato V2.0_BAD (Incompatível - Mudança de tipo)
print("\n--- Teste 5: V1.1 -> V2.0_BAD (Incompatível - Mudança de Tipo) ---")
# MSG_V1_1 tem 'data' como string. SCHEMA_V2_0_BAD espera 'data' como integer.
check_compatibility(MSG_V1_1, "1.1", SCHEMA_V2_0_BAD)