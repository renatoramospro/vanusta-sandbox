import numpy as np
import pandas as pd

# --- Parâmetros da Simulação (Conceitual) ---
N_SINAPSES = 100
N_AMOSTRAS = 1000
# Baseline: Pesos sinápticos normais (distribuição Gaussiana)
np.random.seed(42)
baseline_weights = np.random.normal(loc=0.5, scale=0.1, size=N_SINAPSES)

# 1. Simulação de Operação Normal
normal_data = np.tile(baseline_weights, (N_AMOSTRAS, 1))

# 2. Simulação de Ataque LFI (Injeção de Falha)
# Injetamos falhas em 10% das amostras, causando um desvio significativo (corrupção de estado)
attack_indices = np.random.choice(N_AMOSTRAS, size=int(0.1 * N_AMOSTRAS), replace=False)
attack_data = normal_data.copy()
# O ataque causa um desvio de 3 desvios-padrão do baseline
attack_data[attack_indices, :] += np.random.uniform(0.3, 0.5, size=(len(attack_indices), N_SINAPSES))

# Combina dados (Normal + Ataque)
all_data = np.vstack([normal_data, attack_data])

# --- Modelo de Detecção (Usando IQR para robustez contra outliers) ---
def detect_anomaly_iqr(data_row):
    Q1 = np.percentile(data_row, 25)
    Q3 = np.percentile(data_row, 75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    return (data_row < lower_bound) | (data_row > upper_bound)

# Aplica a detecção linha por linha (cada linha é uma medição de estado sináptico)
is_attack = np.array([detect_anomaly_iqr(row) for row in all_data])

# --- Avaliação ---
# Identificamos quais linhas eram ataques reais (índices de attack_indices)
true_positives = np.sum(is_attack[attack_indices])
false_positives = np.sum(is_attack[np.setdiff1d(np.arange(N_AMOSTRAS), attack_indices)])
total_attacks = len(attack_indices)

# Sensibilidade (Recall): TP / (TP + FN)
sensitivity = true_positives / total_attacks if total_attacks > 0 else 0
# Taxa de Falsos Positivos (FPR): FP / (FP + TN)
# TN = Total Normal - FP
true_negatives = N_AMOSTRAS - false_positives
fpr = false_positives / (N_AMOSTRAS - true_negatives) if (N_AMOSTRAS - true_negatives) > 0 else 0

print(f"--- Resultados da Simulação de Detecção ---")
print(f"Total de Ataques Injetados: {total_attacks}")
print(f"Detecções Corretas (TP): {true_positives}")
print(f"Falsos Positivos (FP): {false_positives}")
print(f"Sensibilidade Alcançada: {sensitivity:.4f}")
print(f"Taxa de Falsos Positivos (FPR): {fpr:.4f}")

# Verificação do critério de sucesso (Sensibilidade >= 0.95 e FPR <= 0.05)
if sensitivity >= 0.95 and fpr <= 0.05:
    print("\nVEREDITO: Critério de Sucesso (Sensibilidade/FPR) ATENDIDO na simulação conceitual.")
else:
    print("\nVEREDITO: Critério de Sucesso (Sensibilidade/FPR) NÃO ATENDIDO na simulação conceitual.")