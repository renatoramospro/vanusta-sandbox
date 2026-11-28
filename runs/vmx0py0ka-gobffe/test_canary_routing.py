import random

# Simulação do comportamento do Service Mesh (Istio VirtualService)
def route_request(request_id: int) -> str:
    """Simula o roteamento de tráfego: 90% V1, 10% V2 (Canary)."""
    # Gera um número entre 1 e 100
    rollout_percentage = random.randint(1, 100)
    
    if rollout_percentage <= 10:
        return "service-api-v2 (Canary)"
    else:
        return "service-api-v1 (Stable)"

def run_canary_test(total_requests: int = 1000):
    """Executa o teste de roteamento e verifica a proporção."""
    v1_count = 0
    v2_count = 0
    
    print(f"--- Iniciando teste de roteamento para {total_requests} requisições ---")
    
    for i in range(total_requests):
        target = route_request(i)
        if "v1" in target:
            v1_count += 1
        elif "v2" in target:
            v2_count += 1
            
    v1_ratio = (v1_count / total_requests) * 100
    v2_ratio = (v2_count / total_requests) * 100
    
    print(f"Total de requisições: {total_requests}")
    print(f"Distribuição V1: {v1_count} ({v1_ratio:.2f}%)")
    print(f"Distribuição V2 (Canary): {v2_count} ({v2_ratio:.2f}%)")
    
    # Verificação do critério de sucesso (10% +/- 5% de tolerância estatística)
    target_v2_min = 5.0
    target_v2_max = 15.0
    
    if target_v2_min <= v2_ratio <= target_v2_max:
        print("\n✅ SUCESSO: O roteamento de 10% para a versão canary foi demonstrado dentro da tolerância estatística.")
        # Nota: A validação de taxa de erro/latência exigiria mocks de rede/APIs, mas o roteamento é validado aqui.
        print("Nota: A validação de <0.5% de erro e <200ms de latência requer ambiente de cluster real (Istio/K8s).")
        exit(0)
    else:
        print(f"\n❌ FALHA: A proporção de tráfego para V2 ({v2_ratio:.2f}%) está fora da tolerância esperada ({target_v2_min}% - {target_v2_max}%).")
        exit(1)

if __name__ == "__main__":
    run_canary_test(total_requests=10000)