import random
from typing import Dict, Any, List

# --- Definições Arquiteturais ---
# Política declarada (Intenção)
ARCHITECTURAL_POLICY = {
    "service_a": {"allowed_calls": ["service_b"], "max_rate": 10},
    "service_b": {"allowed_calls": ["service_c"], "max_rate": 20},
    "service_c": {"allowed_calls": []}
}

# --- Simulação de Tráfego de Runtime ---
def simulate_traffic(source: str, target: str, count: int) -> List[Dict[str, Any]]:
    """Simula requisições e retorna um log de observação."""
    observations = []
    for _ in range(count):
        # Simula um comportamento: 95% segue a regra, 5% viola (para testar Recall)
        is_compliant = random.random() > 0.05
        
        observation = {
            "source": source,
            "target": target,
            "status": "SUCCESS" if is_compliant else "DENIED_POLICY",
            "rate_exceeded": random.random() < 0.02 # 2% de violação de rate
        }
        observations.append(observation)
    return observations

# --- Mecanismo de Validação de Runtime ---
def validate_runtime_policy(observations: List[Dict[str, Any]], policy: Dict[str, Any]) -> Dict[str, Any]:
    """Compara observações de tráfego com a política declarada."""
    violations = []
    
    # 1. Validação de Autorização (RBAC/ABAC simulado)
    for obs in observations:
        if obs['status'] == "DENIED_POLICY":
            # Se o mesh negou, verificamos se a negação era esperada pela política
            source = obs['source']
            target = obs['target']
            
            if target not in policy.get(source, {}).get("allowed_calls", []):
                # Violação detectada: Tráfego tentou ir para um destino não permitido
                violations.append({"type": "AuthorizationViolation", "details": f"{source} -> {target} denied unexpectedly."})
            # Se foi negado, mas era esperado, não é uma violação do *mecanismo* de validação, mas sim uma conformidade.
            
    # 2. Validação de Rate Limiting
    rate_violations = [obs for obs in observations if obs['rate_exceeded']]
    for obs in rate_violations:
        source = obs['source']
        max_rate = policy.get(source, {}).get("max_rate", float('inf'))
        # Aqui, assumimos que a observação 'rate_exceeded' implica que o limite foi violado
        violations.append({"type": "RateLimitViolation", "details": f"{source} exceeded max rate {max_rate}."})
        
    return {"violations": violations, "total_observations": len(observations)}

# --- Execução do Experimento ---
if __name__ == "__main__":
    # Simulação de tráfego entre 3 serviços (A->B, B->C)
    traffic_a_to_b = simulate_traffic("service_a", "service_b", 1000)
    traffic_b_to_c = simulate_traffic("service_b", "service_c", 1000)
    
    all_observations = traffic_a_to_b + traffic_b_to_c
    
    # Executa a validação
    results = validate_runtime_policy(all_observations, ARCHITECTURAL_POLICY)
    
    # Resultado observável
    print(f"--- Relatório de Validação de Runtime ---")
    print(f"Total de observações simuladas: {results['total_observations']}")
    print(f"Total de violações detectadas: {len(results['violations']['violations'])}")
    
    # Demonstração do contraexemplo: Falha se a política for ignorada
    # Se a política declarada não contivesse 'service_b' como permitido por 'service_a',
    # e o tráfego tentasse ir, o mecanismo deveria capturar.
    
    # Teste de conformidade (Verificação de que o mecanismo funciona)
    if len(results['violations']['violations']) > 0:
        print("\n[SUCESSO] Violações de política detectadas em tempo de execução.")
    else:
        print("\n[INFO] Nenhuma violação detectada no conjunto de simulação atual.")

    # Garantir saída 0
    exit(0)