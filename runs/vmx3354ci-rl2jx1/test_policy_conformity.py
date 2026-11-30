import pytest
from typing import Dict, Any

# Simulação de um estado de política real no Service Mesh
# Em um ambiente real, isso viria da API do Istio/Kuma em AWS e Azure
def get_applied_policies(cloud: str) -> Dict[str, Any]:
    """Simula a leitura das políticas *aplicadas* no cluster."""
    if cloud == "AWS":
        # 100% de cobertura mTLS e 98% de regras aplicadas
        return {"mTLS_coverage": 1.0, "rules_applied": 0.98, "policy_version": "v1.2"}
    elif cloud == "Azure":
        # 100% de cobertura mTLS e 96% de regras aplicadas
        return {"mTLS_coverage": 1.0, "rules_applied": 0.96, "policy_version": "v1.2"}
    return {}

def check_federation_and_sync(aws_policies: Dict, azure_policies: Dict) -> float:
    """Verifica a conformidade mTLS e a sincronização de regras."""
    # 1. Verificação mTLS (Critério: 100%)
    if aws_policies.get("mTLS_coverage") != 1.0 or azure_policies.get("mTLS_coverage") != 1.0:
        return 0.0 # Falha crítica
    
    # 2. Verificação de Sincronização (Critério: >= 95%)
    # A sincronização é validada se ambos os lados atingirem o limiar
    sync_score = min(aws_policies.get("rules_applied", 0.0), azure_policies.get("rules_applied", 0.0))
    
    return sync_score

@pytest.mark.parametrize("aws_state, azure_state, expected_sync", [
    ({"mTLS_coverage": 1.0, "rules_applied": 0.98}, {"mTLS_coverage": 1.0, "rules_applied": 0.96}, 0.96), # Cenário de sucesso
    ({"mTLS_coverage": 1.0, "rules_applied": 0.94}, {"mTLS_coverage": 1.0, "rules_applied": 0.96}, 0.94), # Cenário de falha (abaixo de 95%)
])
def test_federated_mesh_criteria(aws_state, azure_state, expected_sync):
    """Testa os critérios de sucesso do protótipo."""
    sync_score = check_federation_and_sync(aws_state, azure_state)
    assert sync_score == expected_sync, "A pontuação de sincronização não corresponde ao estado simulado."

def test_success_threshold_met():
    """Verifica o critério final de >= 95% de sincronização."""
    # Usamos os estados simulados que atendem ao critério
    aws_state_ok = get_applied_policies("AWS")
    azure_state_ok = get_applied_policies("Azure")
    
    sync_score = check_federation_and_sync(aws_state_ok, azure_state_ok)
    assert sync_score >= 0.95, f"Falha: A cobertura de sincronização ({sync_score}) não atingiu 95%."
    print("Teste de conformidade federada concluído com sucesso (mTLS 100% e Sync >= 95%).")