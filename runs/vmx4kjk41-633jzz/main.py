import json
from typing import Dict, Any

# --- Definição de Schemas (Versões) ---
# Versão 1: Estrutura base
SCHEMA_V1 = {
    "version": 1,
    "id": "uuid-v1",
    "data_payload": 100
}

# Versão 2: Adição de um campo opcional 'metadata'
SCHEMA_V2 = {
    "version": 2,
    "id": "uuid-v2",
    "data_payload": 200,
    "metadata": "info_v2"
}

# Versão 3 (Atual): Estrutura alvo. 'data_payload' mudou de tipo (int -> str)
SCHEMA_V3 = {
    "version": 3,
    "id": "uuid-v3",
    "data_payload": "300_string",  # Mudança de tipo
    "metadata": "info_v3"
}

# --- Mecanismo de Desserialização Retroativa ---

def deserialize_vanusta_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Tenta desserializar um payload de qualquer versão conhecida (V1, V2, V3)
    para o formato esperado pela Versão 3, garantindo compatibilidade retroativa.
    """
    version = payload.get("version")
    
    if version == 3:
        # Já está na versão alvo
        return payload
    
    elif version == 2:
        # Migração V2 -> V3: Adicionar campo 'metadata' se ausente (embora V2 o tenha, simulamos a lógica)
        # E garantir que data_payload seja string (como em V3)
        migrated = payload.copy()
        if 'metadata' not in migrated:
            migrated['metadata'] = "default_v3_metadata"
        
        # Aplica a regra de mudança de esquema: int -> str
        migrated['data_payload'] = str(migrated['data_payload'])
        
        # Atualiza a versão para o formato interno V3
        migrated['version'] = 3
        return migrated

    elif version == 1:
        # Migração V1 -> V3: Adicionar 'metadata' e converter 'data_payload'
        migrated = payload.copy()
        migrated['metadata'] = "default_v3_metadata"
        
        # Aplica a regra de mudança de esquema: int -> str
        migrated['data_payload'] = str(migrated['data_payload'])
        
        # Atualiza a versão para o formato interno V3
        migrated['version'] = 3
        return migrated
    
    else:
        raise ValueError(f"Versão de payload desconhecida: {version}")

# --- Teste de Sucesso (Leitura de N-2 com código N) ---
# Código compilado para Versão N=3. Testar leitura de Versão N-2=1.
VERSION_N = 3
VERSION_N_MINUS_2 = 1

# 1. Serializa o payload da versão N-2 (V1)
payload_v1 = SCHEMA_V1
print(f"--- Payload de Teste (Versão {VERSION_N_MINUS_2}) ---")
print(json.dumps(payload_v1, indent=2))

# 2. Desserializa usando o código da Versão N (V3)
try:
    deserialized_payload = deserialize_vanusta_payload(payload_v1)
    
    print("\n--- Resultado da Desserialização (Código V3 lendo V1) ---")
    print(json.dumps(deserialized_payload, indent=2))
    
    # 3. Verificação de Sucesso (Critério de Sucesso Revisado)
    # a) Sucesso na desserialização (sem exceção)
    assert deserialized_payload['version'] == VERSION_N, "Falha: Versão final não é N."
    # b) Integridade de dados (Verificar a conversão de tipo e adição de campos)
    assert deserialized_payload['data_payload'] == "100", "Falha: Conversão de data_payload incorreta."
    assert deserialized_payload['metadata'] == "default_v3_metadata", "Falha: Campo metadata não foi adicionado corretamente."
    
    print("\n✅ SUCESSO: Compatibilidade retroativa V1 -> V3 demonstrada com integridade de dados.")

except ValueError as e:
    print(f"\n❌ FALHA CRÍTICA: Erro de desserialização: {e}")
except AssertionError as e:
    print(f"\n❌ FALHA DE INTEGRIDADE: {e}")
except Exception as e:
    print(f"\n❌ FALHA INESPERADA: {e}")

# --- Ataque ao Equívoco Comum ---
# Equívoco: "Apenas evitar falhas de desserialização é suficiente."
# Contraexemplo: Testar V1, mas esperar que 'data_payload' permaneça int.
print("\n--- Teste de Contraexemplo (Equívoco Comum) ---")
try:
    # Se o mecanismo não for robusto, ele pode ler V1, mas não aplicar a migração de tipo.
    # Vamos forçar a checagem de tipo esperado em V3.
    if isinstance(deserialized_payload['data_payload'], int):
        print("❌ FALHA DO EQUÍVOCO: O payload V1 foi lido, mas o tipo de 'data_payload' permaneceu INT, violando o esquema V3.")
    else:
        print("✅ CORRETO: O mecanismo aplicou a migração de tipo (int -> str), provando que a validação de integridade é necessária.")
except NameError:
    print("Não foi possível executar o contraexemplo pois o teste principal falhou.")
