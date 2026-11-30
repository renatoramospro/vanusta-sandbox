import random

def generate_observability_data():
    """Simula dados de latência e contexto de negócio de um serviço."""
    return {
        "service_id": "service_A",
        "latency_ms": random.randint(50, 500),
        "business_context": random.choice(["checkout", "user_profile", "inventory_check"]),
        "dependency_calls": random.randint(1, 5)
    }

def extract_architectural_features(data):
    """Transforma dados brutos em features arquitetônicas (ex: Pontuação de Acoplamento)."""
    # Regra simplificada: Alto acoplamento se muitas chamadas dependentes E contexto crítico (checkout)
    is_critical_context = data["business_context"] == "checkout"
    
    # Pontuação de Acoplamento (0 a 100): maior é pior arquitetonicamente
    coupling_score = (data["dependency_calls"] * 15) + (50 if is_critical_context else 0)
    coupling_score = min(100, coupling_score)
    
    return {
        "service_id": data["service_id"],
        "latency_ms": data["latency_ms"],
        "coupling_score": coupling_score
    }

def generate_refactoring_recommendation(features):
    """Gera uma recomendação baseada na feature arquitetônica."""
    if features["coupling_score"] > 75:
        return "RECOMENDACAO: Reduzir acoplamento movendo dependências para um serviço de domínio específico (Domain Service)."
    elif features["coupling_score"] > 40:
        return "RECOMENDACAO: Introduzir cache local para reduzir latência e chamadas externas."
    else:
        return "STATUS: Arquitetura estável, nenhuma refatoração urgente sugerida."

# Execução do experimento
obs_data = generate_observability_data()
features = extract_architectural_features(obs_data)
recommendation = generate_refactoring_recommendation(features)

print(f"--- Dados Observáveis Brutos ---")
print(f"Serviço: {obs_data['service_id']}, Latência: {obs_data['latency_ms']}ms, Contexto: {obs_data['business_context']}")
print(f"--- Features Arquitetônicas Extraídas ---")
print(f"Pontuação de Acoplamento: {features['coupling_score']}")
print(f"--- Recomendação Gerada ---")
print(recommendation)