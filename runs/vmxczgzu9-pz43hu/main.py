import numpy as np
import pandas as pd
from scipy.stats import laplace
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

# --- Configurações do Experimento (Baseado no Critério Revisado) ---
N_SAMPLES = 10000
N_ATTRIBUTES = 5
# Orçamento de Privacidade (ε) - Escolha razoável para demonstração
EPSILON = 1.0
DELTA = 1e-5 # Usaremos DP Laplace, então delta é menos crítico, mas mantemos o conceito
# Taxa de redução alvo: 15%
TARGET_REDUCTION = 0.15
# Utilidade alvo: 90% (Precisão de Regressão > 0.9 * Baseline_Accuracy)

# 1. Geração do Dataset Simulado
np.random.seed(42)
# Atributos sensíveis (contínuos para DP Laplace)
X_raw = np.random.normal(loc=50, scale=10, size=(N_SAMPLES, N_ATTRIBUTES))
# Variável alvo (dependente dos atributos)
y_raw = 2 * X_raw[:, 0] - 0.5 * X_raw[:, 2] + 10 + np.random.normal(0, 5, N_SAMPLES)

df_raw = pd.DataFrame(X_raw, columns=[f'A{i}' for i in range(N_ATTRIBUTES)])
df_raw['Target'] = y_raw

print("--- Baseline (Dados Originais) ---")
# Simulação de Baseline de Reidentificação (k-anonymity proxy):
# Em um cenário real, calcularíamos a probabilidade de reidentificação.
# Aqui, usamos um proxy simples: a variância/distribuição original.
# Assumimos um baseline de "risco" baseado na dispersão dos dados.
baseline_risk_proxy = df_raw['A0'].std()
print(f"Baseline Proxy de Risco (Std A0): {baseline_risk_proxy:.2f}")

# 2. Aplicação de Privacidade Diferencial (Laplace Mechanism)
# O ruído é adicionado aos atributos sensíveis (X)
sensitivity = 10 # Sensibilidade máxima esperada para A0 (baseado na escala do dado)
scale = sensitivity / EPSILON
noise = laplace.rvs(loc=0, scale=scale, size=X_raw.shape)
X_dp = X_raw + noise

df_dp = pd.DataFrame(X_dp, columns=[f'A{i}' for i in range(N_ATTRIBUTES)])
df_dp['Target'] = y_raw # O alvo não é perturbado diretamente, apenas os features de entrada

print("\n--- Dados com DP (ε=1.0) ---")
dp_risk_proxy = df_dp['A0'].std()
print(f"Proxy de Risco com DP (Std A0): {dp_risk_proxy:.2f}")

# 3. Validação do Critério de Sucesso
# A. Redução de Reidentificação (Proxy)
reduction = (baseline_risk_proxy - dp_risk_proxy) / baseline_risk_proxy
print(f"\nRedução de Risco Observada: {reduction*100:.2f}% (Alvo: {TARGET_REDUCTION*100:.0f}%)")
reduction_met = reduction >= TARGET_REDUCTION

# B. Utilidade Estatística (Precisão da Regressão)
# Treinamento e Avaliação
model_raw = LinearRegression()
model_raw.fit(df_raw[df_raw.columns[:-1]], df_raw['Target'])
y_pred_raw = model_raw.predict(df_raw[df_raw.columns[:-1]])
mse_raw = mean_squared_error(df_raw['Target'], y_pred_raw)

model_dp = LinearRegression()
model_dp.fit(df_dp[df_dp.columns[:-1]], df_dp['Target'])
y_pred_dp = model_dp.predict(df_dp[df_dp.columns[:-1]])
mse_dp = mean_squared_error(df_dp['Target'], y_pred_dp)

# Utilidade: Comparação de MSE (menor é melhor).
# Definimos utilidade como a proporção do MSE DP em relação ao MSE Raw.
# Se MSE_DP / MSE_Raw < 0.9, a utilidade é > 90%.
utility_ratio = mse_dp / mse_raw
print(f"MSE Baseline (Raw): {mse_raw:.2f}")
print(f"MSE com DP: {mse_dp:.2f}")
print(f"Razão de Utilidade (MSE_DP / MSE_Raw): {utility_ratio:.4f} (Alvo: < 0.90)")
utility_met = utility_ratio < 0.90

# 4. Verificação Final
print("\n--- Resultado Final ---")
print(f"Redução de Reidentificação OK: {reduction_met}")
print(f"Utilidade Estatística OK: {utility_met}")

if reduction_met and utility_met:
    print("Critério de Sucesso ATENDIDO.")
else:
    print("Critério de Sucesso NÃO ATENDIDO.")