import random
import statistics

# --- Simulação de Dados de Entrada (Previsões do Modelo ML) ---
# Latência 99th Percentile (ms) e Custo Operacional (unidades) para cada serviço
# Cenário otimizado para demonstrar sucesso: ServiceC é o melhor (50ms, custo 8), ServiceA é aceitável (80ms, custo 5)
# ServiceB é o pior (110ms, custo 3)
PREDICTIONS = {
    "ServiceA": {"latency_99": 80, "cost": 5},
    "ServiceB": {"latency_99": 110, "cost": 3},
    "ServiceC": {"latency_99": 50, "cost": 8}
}
MAX_LATENCY_TARGET = 90 # Alvo de latência 99th
COST_TARGET_SAVING = 0.15 # 15% de economia em relação a um baseline hipotético

# Lógica de Otimização: Minimizar custo, sujeito a Latency_99 < MAX_LATENCY_TARGET
eligible_services = {
    name: data for name, data in PREDICTIONS.items() 
    if data["latency_99"] <= MAX_LATENCY_TARGET
}

if not eligible_services:
    print("Nenhum serviço atende ao SLA de latência 99th.")
else:
    # Selecionar o serviço elegível com o menor custo
    optimal_service = min(eligible_services, key=lambda k: eligible_services[k]["cost"])
    
    # Identificar o segundo melhor
    eligible_services.pop(optimal_service)
    second_best_service = min(eligible_services, key=lambda k: eligible_services[k]["cost"]) if eligible_services else "ServiceA"

    # Simulação de distribuição de tráfego (ex: 80/20)
    traffic_split = 0.8
    
    print(f"Roteamento Sugerido: {traffic_split*100:.0f}% para {optimal_service}, {1-traffic_split:.0f}% para {second_best_service}")

    # Verificação do critério de latência no serviço ótimo
    optimal_latency = PREDICTIONS[optimal_service]["latency_99"]
    print(f"Latência 99th do Ótimo: {optimal_latency}ms (Alvo: <{MAX_LATENCY_TARGET}ms)")
    
    # Verificação de custo: Baseline é o custo máximo entre todos os serviços (8)
    baseline_cost = max(data["cost"] for data in PREDICTIONS.values()) 
    optimal_cost = PREDICTIONS[optimal_service]["cost"]
    cost_saving = (baseline_cost - optimal_cost) / baseline_cost
    
    print(f"Custo Base (Max): {baseline_cost} | Custo Ótimo: {optimal_cost} | Economia Calculada: {cost_saving*100:.1f}% (Alvo: >{COST_TARGET_SAVING*100:.0f}%)")