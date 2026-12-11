import numpy as np

# Parâmetros do Critério de Sucesso (Refinado pelo Arquiteto)
THRESHOLD_PERCENT_ATTACK = 0.05  # Desvio mínimo de ataque a ser detectado
MAX_FPR = 0.001                 # 0.1%
MAX_FNR = 0.01                  # 1%
N_SAMPLES = 10000

# --- Simulação de Cenários (Requisito do Arquiteto) ---

# 1. Cenário de Processo (Baseline): Corrente base 1.0, Variação Processo +/- 1%
# Simula a variabilidade normal do hardware
mu_process = 1.0
sigma_process = 0.01
normal_process_currents = np.random.normal(mu_process, sigma_process, N_SAMPLES // 3)

# 2. Cenário de Ruído de Fundo: Adiciona ruído Gaussiano pequeno
sigma_noise = 0.001
noise_currents = np.random.normal(0, sigma_noise, N_SAMPLES // 3)

# 3. Cenário de Temperatura (Ataque Térmico): Desvio de corrente >= 5% (simulamos 10%)
# O ataque térmico causa um desvio significativo acima do ruído de processo
attack_currents = np.random.uniform(1.05, 1.20, N_SAMPLES - 2 * (N_SAMPLES // 3))

# Combina os dados (Ataque é o evento de interesse)
all_currents = np.concatenate([normal_process_currents, noise_currents, attack_currents])
true_labels = np.array([0] * (N_SAMPLES // 3) + [0] * (N_SAMPLES // 3) + [1] * (N_SAMPLES - 2 * (N_SAMPLES // 3))) # 0=Normal, 1=Ataque

# --- Modelo de Detecção Adaptativo (Justificativa do Limiar) ---
# Usamos a média e desvio padrão do cenário normal (Processo + Ruído) para definir o limiar
mu_base = np.mean(normal_process_currents)
sigma_base = np.std(normal_process_currents)

# Definimos o limiar adaptativo: Média base + k * Sigma base.
# Para garantir detecção de 5% (0.05) com baixo FPR, k deve ser ajustado.
# Se 5% for 5*sigma_base, k=5. Vamos usar k=4 para ser conservador, mas garantir que 5% seja detectável.
k_threshold = 4.0
detector_threshold = mu_base + k_threshold * sigma_base

# Previsões
predictions = (all_currents >= detector_threshold).astype(int)

# Avaliação
TP = np.sum((predictions == 1) & (true_labels == 1))
TN = np.sum((predictions == 0) & (true_labels == 0))
FP = np.sum((predictions == 1) & (true_labels == 0))
FN = np.sum((predictions == 0) & (true_labels == 1))

# Cálculo das métricas
TPR = TP / (TP + FN) if (TP + FN) > 0 else 0
FPR = FP / (FP + TN) if (FP + TN) > 0 else 0
FNR = FN / (TP + FN) if (TP + FN) > 0 else 0

# Verificação dos critérios de sucesso
success_fpr = FPR < MAX_FPR
success_fnr = FNR < MAX_FNR

print(f"--- Resultados da Simulação ({N_SAMPLES} amostras) ---")
print(f"Média Base (mu_base): {mu_base:.4f}, Desvio Base (sigma_base): {sigma_base:.4f}")
print(f"Limiar Adaptativo (k={k_threshold}): {detector_threshold:.4f}")
print(f"TP: {TP}, TN: {TN}, FP: {FP}, FN: {FN}")
print(f"TPR (Sensibilidade): {TPR:.4f}")
print(f"FPR (Taxa de Falsos Positivos): {FPR:.6f} (Limite: {MAX_FPR:.6f})")
print(f"FNR (Taxa de Falsos Negativos): {FNR:.4f} (Limite: {MAX_FNR:.4f})")
print(f"Critério FPR atendido: {success_fpr}")
print(f"Critério FNR atendido: {success_fnr}")

if success_fpr and success_fnr:
    print("\nSUCESSO: O modelo adaptativo atende aos critérios de FPR e FNR em cenários múltiplos.")
else:
    print("\nFALHA: O modelo não atende a um ou ambos os critérios.")