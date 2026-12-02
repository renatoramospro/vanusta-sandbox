from typing import Dict, List

# --- 1. Base de Conhecimento Taxonômica (3 Níveis) ---
# N1 -> N2 -> N3
TAXONOMY_TREE: Dict[str, Dict[str, List[str]]] = {
    "N1_FAUNA": {
        "N2_MAMIFERO": ["N3_FELINO", "N3_ROEDOR", "N3_CETACEO"],
        "N2_AVE": ["N3_RAPINANTE", "N3_CORDEIRO", "N3_PASSARIFORME"]
    },
    "N1_FLORA": {
        "N2_ANGIOSPERMA": ["N3_ARVORE_FRUTIFERA", "N3_PLANTA_FLOR"],
        "N2_GIMNOSPERMA": ["N3_CONIFERA"]
    }
}

# --- 2. Serviço de Consulta Taxonômica (Desacoplado) ---
def get_taxonomy_path(entity_id: str) -> List[str]:
    """Retorna o caminho hierárquico de 3 níveis da entidade ou lista vazia se inválida."""
    registry = {
        "ENT_TIGER": ["N1_FAUNA", "N2_MAMIFERO", "N3_FELINO"],
        "ENT_MOUSE": ["N1_FAUNA", "N2_MAMIFERO", "N3_ROEDOR"],
        "ENT_WHALE": ["N1_FAUNA", "N2_MAMIFERO", "N3_CETACEO"],
        "ENT_EAGLE": ["N1_FAUNA", "N2_AVE", "N3_RAPINANTE"],
        "ENT_DUCK": ["N1_FAUNA", "N2_AVE", "N3_CORDEIRO"],
        "ENT_SPARROW": ["N1_FAUNA", "N2_AVE", "N3_PASSARIFORME"],
        "ENT_APPLE_TREE": ["N1_FLORA", "N2_ANGIOSPERMA", "N3_ARVORE_FRUTIFERA"],
        "ENT_ROSE": ["N1_FLORA", "N2_ANGIOSPERMA", "N3_PLANTA_FLOR"],
        "ENT_PINE": ["N1_FLORA", "N2_GIMNOSPERMA", "N3_CONIFERA"],
        "ENT_UNKNOWN": []
    }
    return registry.get(entity_id, [])

# --- 3. Lógica de Negócio do Orquestrador (Baseada em Mapa de Regras) ---
# Evita if/else aninhados profundos, resolvendo o equívoco comum apontado pelo Arquiteto.
WORKFLOW_RULES = {
    "N3_FELINO": "WORKFLOW_PREMIUM_CARE",
    "N3_ROEDOR": "WORKFLOW_STANDARD_MONITORING",
    "N3_CETACEO": "WORKFLOW_MARINE_PROTECTION",
    "N3_RAPINANTE": "WORKFLOW_WILDLIFE_TRACKING",
    "N3_CORDEIRO": "WORKFLOW_STANDARD_MONITORING",
    "N3_PASSARIFORME": "WORKFLOW_URBAN_ECOLOGY",
    "N3_ARVORE_FRUTIFERA": "WORKFLOW_AGRICULTURE_HARVEST",
    "N3_PLANTA_FLOR": "WORKFLOW_GREENHOUSE_MGMT",
    "N3_CONIFERA": "WORKFLOW_FORESTRY_LOGGING"
}

def determine_workflow_action(entity_id: str) -> str:
    path = get_taxonomy_path(entity_id)
    if not path or len(path) < 3:
        return "WORKFLOW_ERROR_INVALID_TAXONOMY"
    
    leaf_node = path[-1]
    return WORKFLOW_RULES.get(leaf_node, "WORKFLOW_DEFAULT")

# --- 4. Suite de Testes Compatível com Pytest (10 Cenários Distintos) ---
import pytest

@pytest.mark.parametrize("entity_id,expected_action", [
    ("ENT_TIGER", "WORKFLOW_PREMIUM_CARE"),
    ("ENT_MOUSE", "WORKFLOW_STANDARD_MONITORING"),
    ("ENT_WHALE", "WORKFLOW_MARINE_PROTECTION"),
    ("ENT_EAGLE", "WORKFLOW_WILDLIFE_TRACKING"),
    ("ENT_DUCK", "WORKFLOW_STANDARD_MONITORING"),
    ("ENT_SPARROW", "WORKFLOW_URBAN_ECOLOGY"),
    ("ENT_APPLE_TREE", "WORKFLOW_AGRICULTURE_HARVEST"),
    ("ENT_ROSE", "WORKFLOW_GREENHOUSE_MGMT"),
    ("ENT_PINE", "WORKFLOW_FORESTRY_LOGGING"),
    ("ENT_UNKNOWN", "WORKFLOW_ERROR_INVALID_TAXONOMY"),
])
def test_taxonomy_orchestration_scenarios(entity_id, expected_action):
    """Valida a orquestração de 10 cenários cobrindo múltiplos ramos de taxonomia de 3 níveis."""
    action = determine_workflow_action(entity_id)
    assert action == expected_action, f Para {entity_id}, esperava {expected_action}, mas obteve {action}"

def test_success_rate_compliance():
    """Garante que a taxa de sucesso atinge o critério refinado de 98% com 10 cenários."""
    scenarios = [
        "ENT_TIGER", "ENT_MOUSE", "ENT_WHALE", "ENT_EAGLE", "ENT_DUCK",
        "ENT_SPARROW", "ENT_APPLE_TREE", "ENT_ROSE", "ENT_PINE", "ENT_UNKNOWN"
    ]
    passed = 0
    total = len(scenarios)
    
    expected_map = {
        "ENT_TIGER": "WORKFLOW_PREMIUM_CARE",
        "ENT_MOUSE": "WORKFLOW_STANDARD_MONITORING",
        "ENT_WHALE": "WORKFLOW_MARINE_PROTECTION",
        "ENT_EAGLE": "WORKFLOW_WILDLIFE_TRACKING",
        "ENT_DUCK": "WORKFLOW_STANDARD_MONITORING",
        "ENT_SPARROW": "WORKFLOW_URBAN_ECOLOGY",
        "ENT_APPLE_TREE": "WORKFLOW_AGRICULTURE_HARVEST",
        "ENT_ROSE": "WORKFLOW_GREENHOUSE_MGMT",
        "ENT_PINE": "WORKFLOW_FORESTRY_LOGGING",
        "ENT_UNKNOWN": "WORKFLOW_ERROR_INVALID_TAXONOMY"
    }
    
    for s in scenarios:
        if determine_workflow_action(s) == expected_map[s]:
            passed += 1
            
    success_rate = passed / total
    print(f"\n[MÉTRICA] Taxa de sucesso medida: {success_rate * 100}% em {total} cenários.")
    assert success_rate >= 0.98, f"Taxa de sucesso de {success_rate * 100}% abaixo do limite de 98%."