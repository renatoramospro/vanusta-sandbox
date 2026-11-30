import random
import statistics

# --- Simulação de Dados de Entrada (Previsões do Modelo ML) ---
# Latência 99th Percentile (ms) e Custo Operacional (unidades) para cada serviço
# Serviço A: Mais estável, custo médio
# Serviço B: Mais eficiente em custo, mas mais propenso a picos de latência
# Serviço C: Mais rápido, mas mais caro
PREDICTIONS = {
    "A": {"latency_99": 80, "cost": 10},
    "B": {"latency_99": 110, "cost": 6},
    "C": {"latency_99": 50, "cost": 15}
}

# --- Parâmetros de Otimização (Critério de Sucesso) ---
MAX_LATENCY_TARGET = 90  # Alvo para 99th percentile
COST_WEIGHT = 0.4       # Peso dado ao custo na função objetivo
LATENCY_WEIGHT = 0.6    # Peso dado à latência na função objetivo

def calculate_weighted_score(service_id, predictions):
    """Calcula uma pontuação combinada para decidir o roteamento ótimo."""
    lat = predictions[service_id]["latency_99"]
    cost = predictions[service_id]["cost"]
    
    # Penalidade por exceder o alvo de latência
    latency_penalty = max(0, lat - MAX_LATENCY_TARGET) * 2
    
    # Função objetivo: Minimizar (Peso_L*Lat + Peso_C*Cost + Penalidade)
    score = (LATENCY_WEIGHT * lat) + (COST_WEIGHT * cost) + latency_penalty
    return score

# 1. Calcular pontuações
scores = {}
for service_id in PREDICTIONS:
    scores[service_id] = calculate_weighted_score(service_id, PREDICTIONS)

# 2. Determinar o serviço ótimo (menor score)
optimal_service = min(scores, key=scores.get)
min_score = scores[optimal_service]

# 3. Simular o roteamento (Exemplo: 80% para o ótimo, 20% para o segundo melhor)
sorted_services = sorted(scores, key=scores.get)
second_best_service = sorted_services[1]

# Resultado Observável
print(f"--- Otimização Preditiva ---")
print(f"Pontuações (Score): {scores}")
print(f"Serviço Ótimo Selecionado: {optimal_service} (Score: {min_score:.2f})")
print(f"Roteamento Sugerido: 80% para {optimal_service}, 20% para {second_best_service}")

# Verificação do critério de latência no serviço ótimo
optimal_latency = PREDICTIONS[optimal_service]["latency_99"]
print(f"Latência 99th do Ótimo: {optimal_latency}ms (Alvo: <{MAX_LATENCY_TARGET}ms)")