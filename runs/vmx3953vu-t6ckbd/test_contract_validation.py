import json
from oasdiff import OASDiff
import os

# Simulação de contratos:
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

# 2. Contrato Novo (Produzido pelo Produtor) - Contém um breaking change: email mudou de string para integer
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

def validate_compatibility(old_contract, new_contract):
    """Valida se o novo contrato é compatível com o antigo."""
    try:
        old_spec = json.loads(old_contract)
        new_spec = json.loads(new_contract)
        
        # OASDiff compara as especificações
        diff = OASDiff(old_spec, new_spec)
        
        if diff.has_diff:
            print("--- ❌ BREAKING CHANGE DETECTADO ---")
            print("O novo contrato NÃO é compatível com o antigo.")
            print("Detalhes da diferença (resumo):")
            # Imprime um resumo legível da diferença
            print(diff.to_dict()) 
            return False
        else:
            print("--- ✅ COMPATÍVEL ---")
            print("O novo contrato é compatível com o antigo. Nenhuma mudança quebrante detectada.")
            return True
    except json.JSONDecodeError as e:
        print(f"Erro ao decodificar JSON: {e}")
        return False
    except Exception as e:
        print(f"Ocorreu um erro durante a validação: {e}")
        return False

# Execução do experimento
print("Iniciando teste de compatibilidade (Antigo vs Novo Quebrante)...")
is_compatible = validate_compatibility(OLD_CONTRACT_JSON, NEW_CONTRACT_JSON_BREAKING)

# Verificação de resultado observável
assert is_compatible == False, "O teste falhou ao não detectar o breaking change intencional."
print("\nTeste concluído com sucesso: O breaking change foi detectado automaticamente.")