import numpy as np

# Parâmetros do Critério de Sucesso
THRESHOLD_PERCENT = 0.05  # 5% de desvio de corrente
MAX_FPR = 0.001          # 0.1%
MAX_FNR = 0.01           # 1%

# Simulação de cenários (N=10000 para estabilizar FPR/FNR)
N_SAMPLES = 10000

# 1. Cenário Normal (Corrente base + Ruído de Processo/Fundo)
# Corrente base: 1.0. Variação de processo (simulada): +/- 1% (0.01)
# Ruído de fundo: Gaussiano com desvio padrão pequeno (0.001)
normal_currents = 1.0 + np.random.normal(0, 0.001, N_SAMPLES // 2) + np.random.uniform(-0.01, 0.01, N_SAMPLES // 2)
# 2. Cenário de Ataque (Desvio >= 5%)
# Corrente base: 1.0. Desvio de ataque: 5% a 20% (simulamos 10% para teste)
attack_currents = 1.0 + np.random.uniform(0.05, 0.20, N_SAMPLES // 2)

# Combina os dados
all_currents = np.concatenate([normal_currents, attack_currents])
true_labels = np.array([0] * (N_SAMPLES // 2) + [1] * (N_SAMPLES // 2)) # 0=Normal, 1=Ataque

# Modelo de Detecção: Limiar fixo em 5% de desvio (1.05)
detector_threshold = 1.0 + THRESHOLD_PERCENT
predictions = (all_currents >= detector_threshold).astype(int)

# Avaliação
TP = np.sum((predictions == 1) & (true_labels == 1))
TN = np.sum((predictions == 0) & (true_labels == 0))
FP = np.sum((predictions == 1) & (true_labels == 0))
FN = np.sum((predictions == 0) & (true_labels == 1))

# Cálculo das métricas
TPR = TP / (TP + FN) if (TP + FN) > 0 else 0  # Sensibilidade
FPR = FP / (FP + TN) if (FP + TN) > 0 else 0  # Taxa de Falsos Positivos
TNR = TN / (TN + FP) if (TN + FP) > 0 else 0
FNR = FN / (TP + FN) if (TP + FN) > 0 else 0  # Taxa de Falsos Negativos

# Verificação dos critérios de sucesso
success_fpr = FPR < MAX_FPR
success_fnr = FNR < MAX_FNR

print(f"--- Resultados da Simulação ({N_SAMPLES} amostras) ---")
print(f"TP: {TP}, TN: {TN}, FP: {FP}, FN: {FN}")
print(f"TPR (Sensibilidade): {TPR:.4f}")
print(f"FPR (Taxa de Falsos Positivos): {FPR:.6f} (Limite: {MAX_FPR:.6f})")
print(f"FNR (Taxa de Falsos Negativos): {FNR:.4f} (Limite: {MAX_FNR:.4f})")
print(f"Critério FPR atendido: {success_fpr}")
print(f"Critério FNR atendido: {success_fnr}")

if success_fpr and success_fnr:
    print("\nSUCESSO: O modelo atende aos critérios de FPR e FNR.")
else:
    print("\nFALHA: O modelo não atende a um ou ambos os critérios.")