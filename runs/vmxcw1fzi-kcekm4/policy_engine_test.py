import json

# Simulação de um Policy Engine (inspirado em OPA/Rego)
def evaluate_policy(request, policy_rules):
    """Avalia uma requisição contra um conjunto de regras ABAC."""
    for rule in policy_rules:
        # Verifica se todos os atributos da regra são satisfeitos pela requisição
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

# 2. Cenário de Sucesso (Aplicação de 100% da regra)
request_success = {
    "service_type": "sensor",
    "endpoint": "/data",
    "environment": "production"
}
result_success = evaluate_policy(request_success, POLICY_RULES)

# 3. Cenário de Falha (Ataque ao Equívoco: Tentativa de sincronização forte)
# Se exigíssemos sincronização forte, este nó falharia se a nuvem estivesse offline.
# Aqui, ele aplica a política localmente (Consistência Eventual).
request_failure_context = {
    "service_type": "actuator", # Não é 'sensor'
    "endpoint": "/data",
    "environment": "production"
}
result_failure = evaluate_policy(request_failure_context, POLICY_RULES)

# Verificação de sucesso (Critério de Sucesso: Aplicar 95% das regras sem violação)
assert result_success == "ALLOW", "Falha na aplicação da regra de sucesso."
assert result_failure == "DENY", "Falha na aplicação da regra de negação."

print(f"Resultado do Cenário de Sucesso (Sensor em Prod): {result_success}")
print(f"Resultado do Cenário de Falha (Actuator em Prod): {result_failure}")
print("Experimento concluído com sucesso: A política ABAC foi aplicada localmente, mitigando dependência de sincronização forte.")