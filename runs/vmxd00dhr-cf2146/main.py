import numpy as np
import pandas as pd
from scipy.stats import laplace
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

# --- Configurações do Experimento (Baseado no Critério Revisado) ---
N_SAMPLES = 10000
N_ATTRIBUTES = 5
# Orçamento de Privacidade (ε)
EPSILON = 1.0
# Sensibilidade (L1) para atributos contínuos (assumindo range de 1 a 100)
SENSITIVITY = 100.0
# Alvo de Redução de Reidentificação (Proxy)
TARGET_REDUCTION = 0.15
# Alvo de Utilidade (Razão MSE_DP / MSE_Raw)
TARGET_UTILITY_RATIO = 0.90

# 1. Geração de Dados Sintéticos (Dataset Descrito)
np.random.seed(42)
# Dados brutos (simulando atributos sensíveis)
X_raw = np.random.uniform(1, 100, size=(N_SAMPLES, N_ATTRIBUTES))
# Target dependente dos atributos
y_raw = 5 + 0.5 * X_raw[:, 0] - 0.2 * X_raw[:, 1] + np.random.normal(0, 5, N_SAMPLES)

df_raw = pd.DataFrame(X_raw, columns=[f'A{i}' for i in range(N_ATTRIBUTES)])
df_raw['Target'] = y_raw

# 2. Cálculo do Baseline (Sem DP)
# Proxy de Risco (Variância do primeiro atributo)
baseline_risk_proxy = df_raw['A0'].std()

# 3. Aplicação da Privacidade Diferencial (Laplace)
# Ruído = (Sensitivity / Epsilon) * Laplace_Scale
laplace_scale = SENSITIVITY / EPSILON
X_dp = X_raw.copy()

for i in range(N_ATTRIBUTES):
    # Adiciona ruído Laplace a cada atributo
    noise = laplace.rvs(loc=0, scale=laplace_scale, size=N_SAMPLES)
    X_dp[:, i] = X_raw[:, i] + noise

df_dp = pd.DataFrame(X_dp, columns=[f'A{i}' for i in range(N_ATTRIBUTES)])
df_dp['Target'] = y_raw # O target não é perturbado neste modelo de DP de dados de entrada

print("\n--- Dados com DP (ε=1.0) ---")
dp_risk_proxy = df_dp['A0'].std()
print(f"Proxy de Risco com DP (Std A0): {dp_risk_proxy:.2f}")

# 4. Validação do Critério de Sucesso
# A. Redução de Reidentificação (Proxy)
reduction = (baseline_risk_proxy - dp_risk_proxy) / baseline_risk_proxy
print(f"\nRedução de Risco Observada: {reduction*100:.2f}% (Alvo: {TARGET_REDUCTION*100:.0f}%)")
reduction_met = reduction >= TARGET_REDUCTION

# B. Utilidade Estatística (Precisão da Regressão)
model_raw = LinearRegression()
model_raw.fit(df_raw[df_raw.columns[:-1]], df_raw['Target'])
y_pred_raw = model_raw.predict(df_raw[df_raw.columns[:-1]])
mse_raw = mean_squared_error(df_raw['Target'], y_pred_raw)

model_dp = LinearRegression()
model_dp.fit(df_dp[df_dp.columns[:-1]], df_dp['Target'])
y_pred_dp = model_dp.predict(df_dp[df_dp.columns[:-1]])
mse_dp = mean_squared_error(df_dp['Target'], y_pred_dp)

# Utilidade: MSE_DP / MSE_Raw < 0.90
utility_ratio = mse_dp / mse_raw
print(f"MSE Baseline (Raw): {mse_raw:.2f}")
print(f"MSE com DP: {mse_dp:.2f}")
print(f"Razão de Utilidade (MSE_DP / MSE_Raw): {utility_ratio:.4f} (Alvo: < {TARGET_UTILITY_RATIO:.2f})")
utility_met = utility_ratio < TARGET_UTILITY_RATIO

# 5. Verificação Final
print("\n--- Resultado Final ---")
print(f"Redução de Reidentificação OK: {reduction_met}")
print(f"Utilidade Estatística OK: {utility_met}")

if reduction_met and utility_met:
    print("Critério de Sucesso ATENDIDO.")
else:
    print("Critério de Sucesso NÃO ATENDIDO.")