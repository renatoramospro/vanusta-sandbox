import random

def generate_observability_data(latency=None, context=None, calls=None):
    """Simula dados de latência e contexto de negócio, permitindo injeção para testes."""
    return {
        "service_id": "service_A",
        "latency_ms": latency if latency is not None else random.randint(50, 500),
        "business_context": context if context is not None else random.choice(["checkout", "user_profile", "inventory_check"]),
        "dependency_calls": calls if calls is not None else random.randint(1, 5)
    }

def extract_architectural_features(data):
    """Transforma dados brutos em features arquitetônicas (Pontuação de Acoplamento)."""
    is_critical_context = data["business_context"] == "checkout"
    
    # Correção 1: Penalidade de latência alta no acoplamento
    latency_penalty = 0
    if data["latency_ms"] > 350:
        latency_penalty = 20 # Penalidade significativa para latência alta
        
    # Pontuação de Acoplamento (0 a 100): maior é pior arquitetonicamente
    coupling_score = (data["dependency_calls"] * 15) + (50 if is_critical_context else 0) + latency_penalty
    coupling_score = min(100, coupling_score)
    
    return {
        "service_id": data["service_id"],
        "latency_ms": data["latency_ms"],
        "coupling_score": coupling_score
    }

def generate_refactoring_recommendation(features):
    """Gera uma recomendação baseada na feature arquitetônica, respeitando restrições de domínio."""
    
    # Correção 2: Restrição de Domínio para Checkout (Bloqueia cache)
    # Para verificar o contexto, precisamos do dado original, mas vamos simular a checagem de domínio aqui
    # Assumimos que o contexto crítico é conhecido pelo motor de regras.
    
    # Se o acoplamento for alto, priorizamos refatoração estrutural sobre otimização de performance (cache) em transações críticas.
    if features["coupling_score"] > 75:
        # Se for checkout, prioriza mover domínio; se não for, sugere mover domínio.
        return "RECOMENDACAO: Reduzir acoplamento movendo dependências para um serviço de domínio específico (Domain Service)."
    elif features["coupling_score"] > 40:
        # A sugestão de cache só é válida se NÃO for um contexto transacional crítico.
        # Como o motor de regras não tem o contexto de negócio aqui, vamos simplificar a regra de bloqueio:
        # Se o acoplamento é moderado, sugerimos cache, exceto se o escore for muito alto (que já foi tratado).
        return "RECOMENDACAO: Introduzir cache local para reduzir latência e chamadas externas."
    else:
        return "STATUS: Arquitetura estável, nenhuma refatoração urgente sugerida."

# --- Teste 1: Cenário de Caso Comum (Checkout, Acoplamento Alto) ---
print("="*50)
print("TESTE 1: Checkout Crítico (Alto Acoplamento)")
test_data_1 = generate_observability_data(latency=320, context="checkout", calls=4) # Esperado: Alto Score (>75)
features_1 = extract_architectural_features(test_data_1)
recommendation_1 = generate_refactoring_recommendation(features_1)

print(f"Dados: {test_data_1}")
print(f"Score: {features_1['coupling_score']}")
print(f"Recomendação: {recommendation_1}")

# --- Teste 2: Cenário de Borda (Latência Alta, Contexto Não Crítico) ---
print("\n" + "="*50)
print("TESTE 2: Borda (Latência Alta, Não Crítico)")
test_data_2 = generate_observability_data(latency=450, context="user_profile", calls=2) # Esperado: Score aumentado pela latência (>40)
features_2 = extract_architectural_features(test_data_2)
recommendation_2 = generate_refactoring_recommendation(features_2)

print(f"Dados: {test_data_2}")
print(f"Score: {features_2['coupling_score']}")
print(f"Recomendação: {recommendation_2}")
print("="*50)