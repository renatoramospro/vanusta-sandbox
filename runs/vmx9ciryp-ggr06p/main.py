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
    if source_version == 1 and target_version == 3:
        # V1 -> V3: Renomear user_id para account_id, garantir 'data'
        new_payload = payload.copy()
        if 'user_id' in new_payload:
            new_payload['account_id'] = new_payload.pop('user_id')
        
        # Garantir que 'data' exista para V3 (se não existir, falha lógica, mas aqui simulamos preenchimento)
        if 'data' not in new_payload:
            new_payload['data'] = "default_data_migrated"
        return new_payload
    
    # Adicionar outras regras de migração (V2->V3, V1->V2, etc.)
    return payload # Retorna original se não houver regra de conversão definida

# --- Testes de Compatibilidade ---
def run_compatibility_test(payload_data: Dict[str, Any], producer_version: int, consumer_version: int) -> bool:
    """Executa o fluxo: Produtor (V_prod) -> Consumidor (V_cons)."""
    print(f"\n--- Testando: Produtor V{producer_version} -> Consumidor V{consumer_version} ---")
    
    # 1. Obter esquemas
    schemas = {1: SCHEMA_V1, 2: SCHEMA_V2, 3: SCHEMA_V3}
    
    if producer_version not in schemas or consumer_version not in schemas:
        print("ERRO DE TESTE: Versão não definida.")
        return False

    # 2. Validação do Produtor (Garante que o produtor está correto)
    if not validate_payload(payload_data, schemas[producer_version]):
        print(f"ERRO DE TESTE: Payload V{producer_version} inválido.")
        return False

    # 3. Conversão (Se necessário)
    payload_to_consume = payload_data
    if producer_version != consumer_version:
        payload_to_consume = convert_payload(payload_data, producer_version, consumer_version)
        print(f"INFO: Payload convertido de V{producer_version} para V{consumer_version}.")

    # 4. Validação do Consumidor (O critério de sucesso)
    is_valid_for_consumer = validate_payload(payload_to_consume, schemas[consumer_version])
    
    if is_valid_for_consumer:
        print(f"SUCESSO: Transação processada corretamente para V{consumer_version}.")
        return True
    else:
        print(f"FALHA: Transação NÃO processada corretamente para V{consumer_version}.")
        return False

# --- Execução Principal ---
if __name__ == "__main__":
    # Cenário 1: Produtor V1 (Legado) -> Consumidor V3 (Atual)
    # Payload V1: {'user_id': 100, 'data': 'info_v1'}
    payload_v1_ok = {"user_id": 100, "data": "info_v1"}
    result1 = run_compatibility_test(payload_v1_ok, producer_version=1, consumer_version=3)

    # Cenário 2: Produtor V2 (Intermediário) -> Consumidor V3 (Atual)
    # Payload V2: {'user_id': 200} (data opcional)
    payload_v2_ok = {"user_id": 200}
    result2 = run_compatibility_test(payload_v2_ok, producer_version=2, consumer_version=3)

    # Cenário 3: Contraexemplo (Equívoco Comum): Removendo campo esperado pelo consumidor V3
    # O consumidor V3 exige 'data'. Se o produtor V1 enviar sem 'data' (violando V1), mas o teste focar apenas na conversão, falha.
    # Vamos testar um payload V1 que viola o próprio V1 (mas o validador do produtor deve pegar)
    payload_v1_bad = {"user_id": 300} # Falta 'data' exigido por V1
    result3 = run_compatibility_test(payload_v1_bad, producer_version=1, consumer_version=3)
    
    # Cenário 4: Produtor V3 -> Consumidor V3 (Baseline)
    payload_v3_ok = {"account_id": 400, "data": "info_v3"}
    result4 = run_compatibility_test(payload_v3_ok, producer_version=3, consumer_version=3)

    # Métrica de Sucesso: Todos os testes de integração (1, 2, 4) devem passar. O teste 3 deve falhar no produtor.
    total_tests = 4
    successful_tests = sum([result1, result2, result3, result4])
    
    print("\n=========================================")
    print(f"RESUMO FINAL: {successful_tests}/{total_tests} testes passaram.")
    
    # Critério de Sucesso Reforçado: Todos os testes de integração (1, 2, 4) devem passar.
    # Se o teste 3 falhar (o que é esperado, pois viola o contrato V1), isso não conta como falha de COMPATIBILIDADE, mas sim de VALIDAÇÃO do produtor.
    
    # Verificação do critério de sucesso (95% -> todos os testes de integração válidos passam)
    # Testes de integração válidos: (1, 2, 4)
    integration_tests = [result1, result2, result4]
    if all(integration_tests):
        print("CRITÉRIO DE SUCESSO ATINGIDO: Todos os testes de integração válidos passaram.")
    else:
        print("CRITÉRIO DE SUCESSO FALHOU: Pelo menos um teste de integração falhou.")
        
    # Ataque ao Equívoco Comum: "Um campo opcional pode ser removido sem impacto"
    # O Cenário 2 (V2 -> V3) prova que a remoção de 'data' de 'required' em V2 não quebrou o consumidor V3,
    # mas o Cenário 1 (V1 -> V3) prova que a migração deve *garantir* a presença do campo obrigatório V3 ('data'),
    # mesmo que o produtor V1 o forneça, ou que o adaptador o preencha.
    if result1 and result2 and result4:
        print("\nVERIFICAÇÃO DE EQUÍVOCO: A remoção de campos opcionais (V2) é segura, mas a migração (V1->V3) exige *garantia* de campos obrigatórios do consumidor.")
    else:
        print("\nVERIFICAÇÃO DE EQUÍVOCO: Falha na demonstração do mecanismo de garantia de contrato.")