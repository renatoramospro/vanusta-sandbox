import json
from typing import Dict, Any, List

# --- Definições de Esquema (Simulação) ---
# Versão 1: Campo 'user_id' obrigatório.
SCHEMA_V1 = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"},
        "data": {"type": "string"}
    },
    "required": ["user_id", "data"]
}

# Versão 2: 'user_id' permanece, mas 'data' se torna opcional.
SCHEMA_V2 = {
    "type": "object",
    "properties": {
        "user_id": {"type": "integer"},
        "data": {"type": "string"}
    },
    "required": ["user_id"] # 'data' removido de required
}

# Versão 3 (Atual): 'user_id' é renomeado para 'account_id' e 'data' é obrigatório.
SCHEMA_V3 = {
    "type": "object",
    "properties": {
        "account_id": {"type": "integer"},
        "data": {"type": "string"}
    },
    "required": ["account_id", "data"]
}

# --- Função de Validação Simplificada (Simula um validador JSON Schema) ---
def validate_payload(payload: Dict[str, Any], schema: Dict[str, Any]) -> bool:
    """Valida um payload contra um esquema simples."""
    if schema.get("type") != "object":
        return False
    
    # Verifica campos obrigatórios
    for field in schema.get("required", []):
        if field not in payload:
            print(f"VALIDAÇÃO FALHOU: Campo obrigatório '{field}' ausente.")
            return False
    
    # Verifica tipos básicos (simplificado)
    for prop_name, prop_schema in schema.get("properties", {}).items():
        if prop_name in payload:
            expected_type = prop_schema.get("type")
            actual_type = type(payload[prop_name]).__name__
            if expected_type == "integer" and actual_type != "int":
                print(f"VALIDAÇÃO FALHOU: '{prop_name}' esperado como {expected_type}, mas é {actual_type}.")
                return False
            # Adicionar mais verificações de tipo conforme necessário
            
    return True

# --- Função de Conversão (Simula um Adapter/Mapper) ---
def convert_payload(payload: Dict[str, Any], source_version: int, target_version: int) -> Dict[str, Any]:
    """Converte um payload de uma versão para outra, se possível."""
    new_payload = payload.copy()
    
    if source_version == 1 and target_version == 3:
        # V1 -> V3: Renomear user_id para account_id, garantir 'data'
        if 'user_id' in new_payload:
            new_payload['account_id'] = new_payload.pop('user_id')
        
        # Garantir que 'data' exista para V3
        if 'data' not in new_payload:
            new_payload['data'] = "default_data_migrated"
        return new_payload
    
    # CORREÇÃO OBRIGATÓRIA: V2 -> V3: Renomear user_id para account_id, garantir 'data'
    elif source_version == 2 and target_version == 3:
        if 'user_id' in new_payload:
            new_payload['account_id'] = new_payload.pop('user_id')
        
        # Garantir que 'data' exista para V3
        if 'data' not in new_payload:
            new_payload['data'] = "default_data_migrated"
        return new_payload
    
    # Retorna original se não houver regra de conversão definida
    return new_payload

# --- Testes de Compatibilidade ---
def run_compatibility_test(payload_data: Dict[str, Any], source_version: int, target_version: int, test_name: str) -> bool:
    """Executa um teste de compatibilidade: Produtor (source) -> Consumidor (target)."""
    print(f"\n--- Testando: Produtor V{source_version} -> Consumidor V{target_version} ---")
    
    # 1. Conversão (Adaptação)
    converted_payload = convert_payload(payload_data, source_version, target_version)
    print(f"INFO: Payload convertido de V{source_version} para V{target_version}.")
    
    # 2. Validação pelo Consumidor (Target Schema)
    is_valid = validate_payload(converted_payload, globals()[f"SCHEMA_V{target_version}"])
    
    if is_valid:
        print(f"SUCESSO: Transação processada corretamente para V{target_version}.")
        return True
    else:
        print(f"FALHA: Transação NÃO processada corretamente para V{target_version}.")
        return False

# --- Dados de Teste ---
# V1 Payload (user_id, data)
payload_v1 = {"user_id": 101, "data": "info_v1"}
# V2 Payload (user_id, data opcional)
payload_v2 = {"user_id": 202} # Sem 'data' para testar garantia de V3
# V3 Payload (account_id, data obrigatório)
payload_v3 = {"account_id": 303, "data": "info_v3"}

# --- Execução dos Testes ---
# Teste 1: V1 -> V3 (Integração Válida)
result1 = run_compatibility_test(payload_v1, 1, 3, "V1->V3")
# Teste 2: V2 -> V3 (Integração Válida - CORRIGIDO)
result2 = run_compatibility_test(payload_v2, 2, 3, "V2->V3")
# Teste 3: V1 -> V1 (Teste de Validação Produtor - Esperado FALHA, não conta para critério de compatibilidade)
result3 = run_compatibility_test(payload_v1, 1, 1, "V1->V1")
# Teste 4: V3 -> V3 (Integração Válida)
result4 = run_compatibility_test(payload_v3, 3, 3, "V3->V3")

total_tests = 4
successful_tests = sum([result1, result2, result3, result4])

print("\n=========================================")
print(f"RESUMO FINAL: {successful_tests}/{total_tests} testes passaram.")

# Critério de Sucesso Reforçado: Todos os testes de integração válidos (1, 2, 4) devem passar.
integration_tests = [result1, result2, result4]
if all(integration_tests):
    print("CRITÉRIO DE SUCESSO ATINGIDO: Todos os testes de integração válidos passaram.")
else:
    print("CRITÉRIO DE SUCESSO FALHOU: Pelo menos um teste de integração falhou.")
    
# Ataque ao Equívoco Comum: "Um campo opcional pode ser removido sem impacto"
if result1 and result2 and result4:
    print("\nVERIFICAÇÃO DE EQUÍVOCO: A remoção de campos opcionais (V2) é segura, mas a migração (V1->V3) exige *garantia* de campos obrigatórios do consumidor (via adaptador).")
else:
    print("\nVERIFICAÇÃO DE EQUÍVOCO: Falha na demonstração do mecanismo de garantia de contrato.")