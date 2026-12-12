import time
import random
import math
import statistics

# --- Configurações e Simulação ---
N_NORMAL = 1000
N_ATTACK = 100
N_FEATURES = 10
SEED = 42
random.seed(SEED)

# Simulação de dados normais (Distribuição Gaussiana simulada com random.gauss)
X_normal = [[random.gauss(0, 1) for _ in range(N_FEATURES)] for _ in range(N_NORMAL)]

# Simulação de ataques lógicos (Desvio estatístico: média deslocada)
X_attack = [[x + random.gauss(0.5, 0.1) for x in row] for row in X_normal[:N_ATTACK]]

# --- Modelo de Detecção (Desvio Estatístico - MSE) ---
# 1. Calcular a média e desvio padrão dos dados normais
normal_values = [val for row in X_normal for val in row]
mean_normal = statistics.mean(normal_values)
std_normal = statistics.stdev(normal_values) if len(normal_values) > 1 else 1.0

# Limiar baseado em desvio padrão (ex: 3-sigma para detecção)
THRESHOLD = 3.0 * std_normal

def calculate_mse(data_point):
    # MSE simplificado: distância quadrática da média normal
    return sum([(val - mean_normal)**2 for val in data_point])

# 2. Classificar dados normais (Baseline)
normal_mse = [calculate_mse(row) for row in X_normal]
is_normal_anomaly = [mse > THRESHOLD for mse in normal_mse]

# 3. Classificar dados de ataque
attack_mse = [calculate_mse(row) for row in X_attack]
is_attack_anomaly = [mse > THRESHOLD for mse in attack_mse]

# --- Avaliação de Desempenho ---
total_attacks = N_ATTACK
detected_attacks = sum(is_attack_anomaly)
false_positives = sum(is_normal_anomaly)
true_positives = detected_attacks
false_negatives = total_attacks - detected_attacks

# Cálculo de F1-Score (usando math.fsum para evitar dependência de numpy)
precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

# --- Medição de Latência ---
start_time = time.time()
# Simular inferência em todos os ataques
for row in X_attack:
    calculate_mse(row)
end_time = time.time()
inference_time = (end_time - start_time) * 1000 # em ms

# 4. Resultado Observável
print("\n=========================================")
print("         RELATÓRIO DE EXECUÇÃO")
print("=========================================")
print(f"Latência de Inferência ({N_ATTACK} ataques): {inference_time:.2f} ms (Requisito <= 5ms)")
print(f"Total de ataques simulados: {total_attacks}")
print(f"Ataques detectados: {detected_attacks}")
print(f"Falsos Positivos (Normais classificados como anomalia): {false_positives}")
print(f"F1-Score alcançado: {f1_score:.4f} (Requisito >= 0.90)")
print("AUC-ROC e Robustez: Não calculados neste protótipo simplificado, conforme limitações de dependência.")

# Verificação de sucesso (F1 >= 0.90 e Latência <= 5ms)
if f1_score >= 0.90 and inference_time <= 5.0:
    print("\nVEREDITO: SUCESSO CONCEITUAL VERIFICADO (Métricas de desempenho atendidas).")
else:
    print("\nVEREDITO: FALHA CONCEITUAL (Métricas de desempenho não atendidas).")
print("=========================================")