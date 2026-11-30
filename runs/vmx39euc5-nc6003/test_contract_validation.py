import json
from typing import Dict, Any

# --- Simulação de Lógica de Validação de Contrato (Substituindo oasdiff) ---

def check_type_breaking_change(old_schema: Dict[str, Any], new_schema: Dict[str, Any]) -> bool:
    """Verifica se houve mudança de tipo em campos obrigatórios (Breaking Change)."""
    properties = old_schema.get("properties", {})
    new_properties = new_schema.get("properties", {})
    
    for key, old_prop in properties.items():
        if key in new_properties:
            old_type = old_prop.get("type")
            new_type = new_properties[key].get("type")
            
            # Regra de Breaking Change: Mudança de tipo (ex: string -> integer)
            if old_type != new_type:
                print(f"❌ BREAKING CHANGE DETECTADO: Campo '{key}' mudou de tipo de {old_type} para {new_type}.")
                return True
    return False

def check_backward_compatibility(old_schema: Dict[str, Any], new_schema: Dict[str, Any]) -> bool:
    """Verifica se a adição de campos opcionais é compatível (Backward Compatible)."""
    old_properties = old_schema.get("properties", {})
    new_properties = new_schema.get("properties", {})
    
    # Verifica se há novos campos no novo contrato que não existiam no antigo
    new_keys = set(new_properties.keys())
    old_keys = set(old_properties.keys())
    new_optional_keys = new_keys - old_keys
    
    for key in new_optional_keys:
        # Se o novo campo for adicionado e não tiver 'required: true' (implícito ou explícito), é compatível.
        # Simplificação: se for novo, assumimos que é opcional para fins de BC.
        print(f"✅ COMPATÍVEL: Novo campo opcional '{key}' adicionado.")
    return True

def load_contract(json_str: str) -> Dict[str, Any]:
    """Carrega e retorna a especificação OAS."""
    return json.loads(json_str)

# --- Contratos de Teste ---

# 1. Contrato Antigo (Esperado pelo Consumidor)
OLD_CONTRACT_JSON = """
{
  "openapi": "3.0.0",
  "info": {"title": "ServiceAPI", "version": "1.0.0"},
  "paths": {
    "/users": {
      "get": {
        "responses": {
          "200": {
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "email": {"type": "string"}
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

# 2. Contrato Novo (Produtor) - Cenário 1: Breaking Change (string -> integer)
NEW_CONTRACT_JSON_BREAKING = """
{
  "openapi": "3.0.0",
  "info": {"title": "ServiceAPI", "version": "1.1.0"},
  "paths": {
    "/users": {
      "get": {
        "responses": {
          "200": {
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "email": {"type": "integer"}
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

# 3. Contrato Novo (Produtor) - Cenário 2: Backward Compatible (Adição de campo opcional)
NEW_CONTRACT_JSON_BC = """
{
  "openapi": "3.0.0",
  "info": {"title": "ServiceAPI", "version": "1.2.0"},
  "paths": {
    "/users": {
      "get": {
        "responses": {
          "200": {
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "email": {"type": "string"},
                    "nickname": {"type": "string"}
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

def run_validation_test(old_json: str, new_json: str, test_name: str):
    """Executa a validação e verifica o resultado esperado."""
    print(f"\n==================== TESTE: {test_name} ====================")
    old_spec = load_contract(old_json)
    new_spec = load_contract(new_json)
    
    # 1. Verificar Breaking Change (Backward Compatibility)
    is_breaking = check_type_breaking_change(old_spec, new_spec)
    
    # 2. Verificar Backward Compatibility (Adição de campos)
    is_bc = check_backward_compatibility(old_spec, new_spec)
    
    # Lógica de Sucesso: Se for um teste de Breaking Change, esperamos is_breaking=True. Se for BC, esperamos is_breaking=False.
    if "BREAKING" in test_name:
        assert is_breaking == True, "Falha: O breaking change intencional não foi detectado."
        print("✅ SUCESSO: Breaking Change detectado corretamente.")
    elif "BC" in test_name:
        assert is_breaking == False, "Falha: Mudança compatível foi erroneamente sinalizada como breaking."
        print("✅ SUCESSO: Backward Compatibility validada corretamente.")
    else:
        raise ValueError("Nome de teste inválido.")


# Execução dos cenários
run_validation_test(OLD_CONTRACT_JSON, NEW_CONTRACT_JSON_BREAKING, "Cenário 1: BREAKING CHANGE (string -> integer)")
run_validation_test(OLD_CONTRACT_JSON, NEW_CONTRACT_JSON_BC, "Cenário 2: BACKWARD COMPATIBILITY (Adição de campo opcional)")

print("\n--- Métrica de Sucesso ---")
print("Ambos os cenários críticos (Breaking e BC) foram validados com sucesso, demonstrando a capacidade automatizada de detecção.")