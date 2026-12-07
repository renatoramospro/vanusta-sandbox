import pytest

# Simulação de um Policy Engine (inspirado em OPA/Rego)
def evaluate_policy(request, policy_rules):
    """Avalia uma requisição contra um conjunto de regras ABAC."""
    for rule in policy_rules:
        # Verifica se todos os atributos da regra são satisfeitos pela requisição
        # Filtra 'effect' para garantir que apenas atributos de comparação sejam usados
        match = all(request.get(attr) == rule.get(attr) for attr in rule.keys() if attr != 'effect')
        
        if match:
            return rule.get('effect', 'DENY') # Retorna ALLOW ou DENY
    return 'DENY' # Padrão de negação explícita

# 1. Definição de Políticas (ABAC)
# Regra: Apenas serviços 'sensor' podem acessar o endpoint '/data' se o ambiente for 'production'.
POLICY_RULES = [
    {
        "service_type": "sensor",
        "endpoint": "/data",
        "environment": "production",
        "effect": "ALLOW"
    },
    # Regra de negação explícita para qualquer outra combinação
    {
        "service_type": "unknown",
        "endpoint": "*",
        "environment": "*",
        "effect": "DENY"
    }
]

# Testes estruturados para pytest
def test_policy_success_case():
    """Testa o cenário onde a regra de ALLOW é aplicada corretamente."""
    request_success = {
        "service_type": "sensor",
        "endpoint": "/data",
        "environment": "production"
    }
    result = evaluate_policy(request_success, POLICY_RULES)
    assert result == "ALLOW", "Falha na aplicação da regra de sucesso (Sensor em Prod)."

def test_policy_failure_case_actuator():
    """Testa o cenário onde a regra de DENY é aplicada (Actuator não é Sensor)."""
    request_failure_context = {
        "service_type": "actuator", # Não é 'sensor'
        "endpoint": "/data",
        "environment": "production"
    }
    result = evaluate_policy(request_failure_context, POLICY_RULES)
    assert result == "DENY", "Falha na aplicação da regra de negação (Actuator em Prod)."

def test_policy_default_deny():
    """Testa um caso não mapeado explicitamente, garantindo o padrão de negação."""
    request_unmatched = {
        "service_type": "gateway",
        "endpoint": "/status",
        "environment": "staging"
    }
    # Deve cair no padrão de negação explícita do Policy Engine
    result = evaluate_policy(request_unmatched, POLICY_RULES)
    assert result == "DENY", "Falha ao aplicar o padrão de negação explícita."

print("Experimento corrigido pronto para execução via pytest.")