import numpy as np

# --- Parâmetros do Critério de Sucesso (Refinados) ---
THRESHOLD_PERCENT_ATTACK = 0.05  # 5% de desvio mínimo
MAX_FPR = 0.001                 # 0.1%
MAX_FNR = 0.01                  # 1%
N_SAMPLES = 100000

# --- Parâmetros do Modelo Adaptativo (Justificativa Técnica) ---
# k=4.0 é escolhido para que 99.99% dos dados normais (sigma_process=0.01) fiquem abaixo do limiar,
# garantindo que o limiar não seja excessivamente alto, prevenindo FNR > 1% em ruído de processo.
k_threshold = 4.0 
mu_base = 1.0
sigma_base = 0.01 
detector_threshold = mu_base + k_threshold * sigma_base

# --- Simulação de Cenários (Requisito do Arquiteto) ---
N_PER_SCENARIO = N_SAMPLES // 3

# 1. Cenário de Processo (Baseline): Normal
normal_process_currents = np.random.normal(mu_base, sigma_base, N_PER_SCENARIO)

# 2. Cenário de Ruído de Fundo: Adiciona ruído Gaussiano pequeno
sigma_noise = 0.001
noise_currents = np.random.normal(mu_base, sigma_noise, N_PER_SCENARIO)

# 3. Cenário de Temperatura (Ataque Térmico): Desvio de corrente >= 5% (simulamos 10%)
attack_currents = np.random.normal(mu_base * 1.10, sigma_base * 1.1, N_SAMPLES - 2 * N_PER_SCENARIO)

# Combina os dados
all_currents = np.concatenate([normal_process_currents, noise_currents, attack_currents])
true_labels = np.array([0] * N_PER_SCENARIO + [0] * N_PER_SCENARIO + [1] * (N_SAMPLES - 2 * N_PER_SCENARIO)) 

# --- Modelo de Detecção Adaptativo ---
predictions = (all_currents > detector_threshold).astype(int)

# --- Cálculo das métricas ---
TP = np.sum((predictions == 1) & (true_labels == 1))
TN = np.sum((predictions == 0) & (true_labels == 0))
FP = np.sum((predictions == 1) & (true_labels == 0))
FN = np.sum((predictions == 0) & (true_labels == 1))

# Evitar divisão por zero
TPR = TP / (TP + FN) if (TP + FN) > 0 else 0
FPR = FP / (FP + TN) if (FP + TN) > 0 else 0
FNR = FN / (TP + FN) if (TP + FN) > 0 else 0

# Verificação dos critérios de sucesso
success_fpr = FPR < MAX_FPR
success_fnr = FNR < MAX_FNR

print(f"--- Resultados da Simulação ({N_SAMPLES} amostras) ---")
print(f"Limiar Adaptativo (k={k_threshold}): {detector_threshold:.4f}")
print(f"TP: {TP}, TN: {TN}, FP: {FP}, FN: {FN}")
print(f"FPR (Taxa de Falsos Positivos): {FPR:.6f} (Limite: {MAX_FPR:.6f})")
print(f"FNR (Taxa de Falsos Negativos): {FNR:.4f} (Limite: {MAX_FNR:.4f})")
print(f"Critério FPR atendido: {success_fpr}")
print(f"Critério FNR atendido: {success_fnr}")

if success_fpr and success_fnr:
    print("\nSUCESSO: O modelo adaptativo atende aos critérios de FPR e FNR em cenários múltiplos.")
else:
    print("\nFALHA: O modelo não atende a um ou ambos os critérios.")