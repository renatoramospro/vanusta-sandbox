import random
import pytest

# Simulação do comportamento do Service Mesh (Istio VirtualService)
def route_request(request_id: int) -> str:
    """Simula o roteamento de tráfego: 90% V1, 10% V2 (Canary)."""
    # Gera um número entre 1 e 100
    rollout_percentage = random.randint(1, 100)
    
    if rollout_percentage <= 10:
        return "service-api-v2 (Canary)"
    else:
        return "service-api-v1 (Stable)"

def test_canary_routing_distribution():
    """
    Testa se a distribuição de tráfego simula corretamente 10% para a versão canary (V2).
    Usamos 10000 requisições para garantir estabilidade estatística.
    """
    total_requests = 10000
    v1_count = 0
    v2_count = 0
    
    for i in range(total_requests):
        target = route_request(i)
        if "v1" in target:
            v1_count += 1
        elif "v2" in target:
            v2_count += 1
            
    v2_ratio = (v2_count / total_requests) * 100
    
    # Critério de sucesso estatístico: 10% +/- 5% de tolerância (5% a 15%)
    target_v2_min = 5.0
    target_v2_max = 15.0
    
    # Assert garante que o pytest capture o sucesso ou falha
    assert target_v2_min <= v2_ratio <= target_v2_max, \
        f"A proporção de tráfego para V2 ({v2_ratio:.2f}%) está fora da tolerância esperada ({target_v2_min}% - {target_v2_max}%)."

# Nota: A validação de taxa de erro (<0.5%) e latência (<200ms) requer mocks de rede/APIs
# ou um ambiente de cluster real (Istio/K8s) e não pode ser validada apenas por simulação de roteamento.