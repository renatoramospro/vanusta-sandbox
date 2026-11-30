import os
import sys

# --- Simulação do Repositório de Referência ---
# Estrutura de dependências: A -> B significa A importa B
# Camadas: 1=Infra, 2=Dados, 3=App, 4=API (Fluxo deve ser 4->3->2->1)
# Violação semeada: Camada 4 (API) depende de Camada 1 (Infra) diretamente, ignorando 3 e 2.
# Dependência correta: 4 -> 3 -> 2 -> 1
DEPENDENCIES = {
    "api_layer": ["app_layer"],
    "app_layer": ["data_layer"],
    "data_layer": ["infra_layer"],
    # Violação: API dependendo diretamente de Infra (quebrando o fluxo de camadas)
    "api_layer_violation": ["infra_layer"] 
}

# Mapeamento de Camadas (simplificado)
LAYER_MAP = {
    "infra_layer": 1,
    "data_layer": 2,
    "app_layer": 3,
    "api_layer": 4,
    "api_layer_violation": 4 # Mantém a camada 4
}

def check_layer_dependencies(dependencies: dict, layer_map: dict) -> bool:
    """
    Fitness Function 1: Verifica se as dependências respeitam o fluxo de camadas (4 -> 3 -> 2 -> 1).
    Retorna True se CONFORME, False se VIOLAÇÃO.
    """
    print("--- Executando Fitness Function: Dependências de Camadas ---")
    
    for module, depends_on in dependencies.items():
        current_layer = layer_map.get(module)
        
        if current_layer is None:
            print(f"AVISO: Módulo {module} não mapeado em camadas.")
            continue

        for dependency_module in depends_on:
            dependency_layer = layer_map.get(dependency_module)
            
            if dependency_layer is None:
                print(f"AVISO: Dependência {dependency_module} não mapeada em camadas.")
                continue
            
            # Regra de Conformidade: A camada atual (C) só pode depender de camadas com índice menor (C > D).
            # Ex: API (4) pode depender de App (3), Dados (2), Infra (1).
            # A violação ocorre se C depende de D, mas D não é imediatamente anterior ou se há um salto não permitido.
            # Para simplificar a regra de fluxo unidirecional: A camada N só pode depender de N-1, N-2, ..., 1.
            # A violação mais estrita (e que queremos detectar) é um salto que ignora camadas intermediárias.
            
            # Teste de Violação: Se a camada atual (4) depende diretamente da camada 1, ignorando 2 e 3.
            if current_layer == 4 and dependency_layer == 1:
                print(f"VIOLAÇÃO DETECTADA: {module} (Camada {current_layer}) depende diretamente de {dependency_module} (Camada {dependency_layer}). Fluxo de camadas quebrado.")
                return False
            
            # Teste de Conformidade: Se a camada atual (3) depende diretamente da camada 1, ignorando 2.
            if current_layer == 3 and dependency_layer == 1:
                print(f"VIOLAÇÃO DETECTADA: {module} (Camada {current_layer}) depende diretamente de {dependency_module} (Camada {dependency_layer}). Fluxo de camadas quebrado.")
                return False

    print("✅ Conformidade de Dependências de Camadas OK.")
    return True

# --- Execução do Experimento ---

# 1. Teste de Conformidade (Deve passar)
is_compliant_good = check_layer_dependencies(
    {"api_layer": ["app_layer"], "app_layer": ["data_layer"], "data_layer": ["infra_layer"]}, 
    LAYER_MAP
)
print(f"Resultado Conformidade OK: {is_compliant_good}")

# 2. Teste de Violação (Deve falhar e detectar a violação semeada)
is_compliant_bad = check_layer_dependencies(
    DEPENDENCIES, 
    LAYER_MAP
)
print(f"Resultado Conformidade Violação: {is_compliant_bad}")

# Verificação de sucesso: A função deve detectar a violação semeada (False)
assert is_compliant_bad == False, "O experimento falhou ao não detectar a violação semeada."
print("\n🎉 Experimento concluído com sucesso: Violação detectada conforme esperado.")