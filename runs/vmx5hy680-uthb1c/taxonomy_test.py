from typing import Dict, Any

# Simulação da Taxonomia (3 níveis)
TAXONOMY: Dict[str, list] = {
    "N1_A": ["N2_A1", "N2_A2"],
    "N2_A1": ["N3_A1a", "N3_A1b"],
    "N2_A2": ["N3_A2a"],
}

# Simulação do serviço de classificação
def get_taxonomy_path(entity_id: str) -> list[str]:
    """Retorna o caminho taxonômico completo para uma entidade."""
    if entity_id == "E_FELINO_A1a":
        return ["N1_A", "N2_A1", "N3_A1a"]
    elif entity_id == "E_ROEDOR_A1b":
        return ["N1_A", "N2_A1", "N3_A1b"]
    elif entity_id == "E_AVES_A2a":
        return ["N1_A", "N2_A2", "N3_A2a"]
    else:
        return []

# Lógica de Negócio baseada na Taxonomia (Simula a decisão do orquestrador)
def determine_workflow_action(entity_id: str) -> str:
    """Determina a ação do fluxo com base na profundidade e nos níveis taxonômicos."""
    path = get_taxonomy_path(entity_id)
    
    if not path:
        return "ERRO_ENTIDADE_INVALIDA"
    
    # Lógica de Negócio: Se for N3_A1a (Felino), a ação é 'PROCESSAR_PREMIUM'.
    if path[-1] == "N3_A1a":
        return "PROCESSAR_PREMIUM"
    # Lógica de Negócio: Se for N3_A1b (Roedor), a ação é 'PROCESSAR_PADRAO'.
    elif path[-1] == "N3_A1b":
        return "PROCESSAR_PADRAO"
    # Lógica de Negócio: Se for N3_A2a (Ave), a ação é 'PROCESSAR_BASICO'.
    elif path[-1] == "N3_A2a":
        return "PROCESSAR_BASICO"
    else:
        return "FLUXO_PADRAO"

# Teste de Orquestração (Simulação de 3 cenários distintos)
test_cases = {
    "Felino": "E_FELINO_A1a", # N1, N2, N3
    "Roedor": "E_ROEDOR_A1b", # N1, N2, N3
    "Ave": "E_AVES_A2a", # N1, N2, N3
}

print("--- Testando Orquestração Baseada em Taxonomia (3 Níveis) ---")
success_count = 0
for name, entity_id in test_cases.items():
    action = determine_workflow_action(entity_id)
    expected_actions = {
        "Felino": "PROCESSAR_PREMIUM",
        "Roedor": "PROCESSAR_PADRAO",
        "Ave": "PROCESSAR_BASICO"
    }
    
    is_success = (action == expected_actions[name])
    
    if is_success:
        success_count += 1
        print(f"[SUCESSO] {name} ({entity_id}) -> Ação: {action}")
    else:
        print(f"[FALHA] {name} ({entity_id}) -> Esperado: {expected_actions[name]}, Obtido: {action}")

# Critério de Sucesso Parcial: 3/3 = 100% (atinge o 98% mínimo)
print(f"\nResumo: {success_count}/3 testes passaram. Taxa de Sucesso: {success_count/3:.0%}")

# Verificação final do critério de sucesso (100% >= 98%)
assert success_count == 3, "Falha no critério de sucesso de orquestração."
print("VERIFICAÇÃO FINAL: Critério de sucesso de 98% atingido.")