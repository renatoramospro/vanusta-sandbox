from typing import Dict, List, Optional

# --- 1. Base de Conhecimento Taxonômica (Árvore de 3 Níveis) ---
TAXONOMY_TREE: Dict[str, Dict[str, List[str]]] = {
    "N1_FAUNA": {
        "N2_MAMIFERO": ["N3_FELINO", "N3_ROEDOR", "N3_CETACEO", "N3_CARNIVORO"],
        "N2_AVE": ["N3_RAPINANTE", "N3_CORDEIRO", "N3_PASSARIFORME"]
    },
    "N1_FLORA": {
        "N2_ANGIOSPERMA": ["N3_ARVORE_FRUTIFERA", "N3_PLANTA_FLOR"],
        "N2_GIMNOSPERMA": ["N3_CONIFERA"]
    }
}

# --- 2. Serviço de Consulta Taxonômica com Validação Estrutural ---
def get_taxonomy_path(entity_id: str) -> List[str]:
    """Retorna o caminho hierárquico de 3 níveis da entidade se válido estruturalmente."""
    registry = {
        "ENT_TIGER": ["N1_FAUNA", "N2_MAMIFERO", "N3_FELINO"],
        "ENT_MOUSE": ["N1_FAUNA", "N2_MAMIFERO", "N3_ROEDOR"],
        "ENT_WHALE": ["N1_FAUNA", "N2_MAMIFERO", "N3_CETACEO"],
        "ENT_WOLF": ["N1_FAUNA", "N2_MAMIFERO", "N3_CARNIVORO"],
        "ENT_EAGLE": ["N1_FAUNA", "N2_AVE", "N3_RAPINANTE"],
        "ENT_DUCK": ["N1_FAUNA", "N2_AVE", "N3_CORDEIRO"],
        "ENT_SPARROW": ["N1_FAUNA", "N2_AVE", "N3_PASSARIFORME"],
        "ENT_APPLE_TREE": ["N1_FLORA", "N2_ANGIOSPERMA", "N3_ARVORE_FRUTIFERA"],
        "ENT_ROSE": ["N1_FLORA", "N2_ANGIOSPERMA", "N3_PLANTA_FLOR"],
        "ENT_PINE": ["N1_FLORA", "N2_GIMNOSPERMA", "N3_CONIFERA"],
        # Casos de borda / adversariais
        "ENT_INCOMPLETE": ["N1_FAUNA", "N2_MAMIFERO"], # Menos de 3 níveis
        "ENT_INVALID_HIERARCHY": ["N1_FLORA", "N2_MAMIFERO", "N3_FELINO"], # Cruzamento inválido
        "ENT_UNKNOWN": []
    }
    return registry.get(entity_id, [])

def validate_taxonomy_integrity(path: List[str]) -> bool:
    """Valida se o caminho de 3 níveis pertence estritamente à árvore taxonômica oficial."""
    if len(path) != 3:
        return False
    n1, n2, n3 = path
    if n1 not in TAXONOMY_TREE:
        return False
    if n2 not in TAXONOMY_TREE[n1]:
        return False
    if n3 not in TAXONOMY_TREE[n1][n2]:
        return False
    return True

# --- 3. Lógica de Negócio do Orquestrador ---
WORKFLOW_RULES = {
    "N3_FELINO": "WORKFLOW_PREMIUM_CARE",
    "N3_ROEDOR": "WORKFLOW_STANDARD_MONITORING",
    "N3_CETACEO": "WORKFLOW_MARINE_PROTECTION",
    "N3_CARNIVORO": "WORKFLOW_WILDLIFE_TRACKING",
    "N3_RAPINANTE": "WORKFLOW_WILDLIFE_TRACKING",
    "N3_CORDEIRO": "WORKFLOW_STANDARD_MONITORING",
    "N3_PASSARIFORME": "WORKFLOW_URBAN_ECOLOGY",
    "N3_ARVORE_FRUTIFERA": "WORKFLOW_AGRICULTURE_HARVEST",
    "N3_PLANTA_FLOR": "WORKFLOW_GREENHOUSE_MGMT",
    "N3_CONIFERA": "WORKFLOW_FORESTRY_LOGGING"
}

def determine_workflow_action(entity_id: str) -> str:
    path = get_taxonomy_path(entity_id)
    
    # Validação estrutural rigorosa antes de aplicar o mapa de regras
    if not validate_taxonomy_integrity(path):
        return "WORKFLOW_ERROR_INVALID_TAXONOMY"
        
    n3_category = path[2]
    return WORKFLOW_RULES.get(n3_category, "WORKFLOW_ERROR_UNKNOWN_RULE")

# --- 4. Suite de Testes (Pytest) ---
def test_taxonomy_orchestration_suite():
    scenarios = [
        "ENT_TIGER", "ENT_MOUSE", "ENT_WHALE", "ENT_WOLF",
        "ENT_EAGLE", "ENT_DUCK", "ENT_SPARROW", 
        "ENT_APPLE_TREE", "ENT_ROSE", "ENT_PINE",
        "ENT_INCOMPLETE", "ENT_INVALID_HIERARCHY", "ENT_UNKNOWN"
    ]
    
    expected_map = {
        "ENT_TIGER": "WORKFLOW_PREMIUM_CARE",
        "ENT_MOUSE": "WORKFLOW_STANDARD_MONITORING",
        "ENT_WHALE": "WORKFLOW_MARINE_PROTECTION",
        "ENT_WOLF": "WORKFLOW_WILDLIFE_TRACKING",
        "ENT_EAGLE": "WORKFLOW_WILDLIFE_TRACKING",
        "ENT_DUCK": "WORKFLOW_STANDARD_MONITORING",
        "ENT_SPARROW": "WORKFLOW_URBAN_ECOLOGY",
        "ENT_APPLE_TREE": "WORKFLOW_AGRICULTURE_HARVEST",
        "ENT_ROSE": "WORKFLOW_GREENHOUSE_MGMT",
        "ENT_PINE": "WORKFLOW_FORESTRY_LOGGING",
        "ENT_INCOMPLETE": "WORKFLOW_ERROR_INVALID_TAXONOMY",
        "ENT_INVALID_HIERARCHY": "WORKFLOW_ERROR_INVALID_TAXONOMY",
        "ENT_UNKNOWN": "WORKFLOW_ERROR_INVALID_TAXONOMY"
    }
    
    passed = 0
    total = len(scenarios)
    
    for s in scenarios:
        action = determine_workflow_action(s)
        expected_action = expected_map[s]
        assert action == expected_action, f"Para {s}, esperava {expected_action}, mas obteve {action}"
        if action == expected_action:
            passed += 1
            
    success_rate = passed / total
    print(f"\n[MÉTRICA] Taxa de sucesso medida: {success_rate * 100:.2f}% em {total} cenários.")
    assert success_rate >= 0.98, f"Taxa de sucesso de {success_rate * 100}% abaixo do limite de 98%."