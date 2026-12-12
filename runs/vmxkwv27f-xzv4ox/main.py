import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
import random

# 1. Simulação de Dados (Representando diferentes cenários de teste)
# Features: Carga (req/s), Nós, Replicação (fator), Topologia (0=Mesh, 1=Ring)
np.random.seed(42)
N_SAMPLES = 1000
X = pd.DataFrame({
    'carga_req_s': np.random.uniform(10, 500, N_SAMPLES),
    'num_nos': np.random.randint(3, 10, N_SAMPLES),
    'fator_repl': np.random.uniform(2, 5, N_SAMPLES),
    'topologia': np.random.randint(0, 2, N_SAMPLES)
})

# Target: Custo de Transação (ms) - Simulação baseada em relação não linear
# Custo = 5 + 0.01*Carga + 1*Nós + 2*Repl + ruído
true_cost = (5 + 0.01 * X['carga_req_s'] + 1 * X['num_nos'] + 2 * X['fator_repl']) * (1 + X['topologia'] * 0.1)
noise = np.random.normal(0, 5, N_SAMPLES) # Ruído de medição
Y = true_cost + noise

# 2. Treinamento do Modelo
X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.2, random_state=42)
model = LinearRegression()
model.fit(X_train, y_train)

# 3. Previsão e Avaliação
y_pred = model.predict(X_test)

# Cálculo das métricas refinadas
mae = mean_absolute_error(y_test, y_pred)
# MAPE requer que y_test não seja zero, o que é garantido aqui
mape = mean_absolute_percentage_error(y_test, y_pred)

# 4. Teste do Critério de Sucesso (Simulação P90)
# Para simular o P90, ordenamos os custos reais e preditos e pegamos o 90º percentil
p90_real = np.percentile(y_test, 90)
p90_pred = np.percentile(y_pred, 90)

# Verificação do critério P90 (Erro Absoluto no P90)
p90_error_abs = abs(p90_real - p90_pred)

print(f"--- Resultados da Simulação ---")
print(f"MAE (Erro Absoluto Médio): {mae:.2f} ms (Meta < 15ms)")
print(f"MAPE (Erro Relativo Médio): {mape*100:.2f}% (Meta < 5%)")
print(f"P90 Real: {p90_real:.2f} ms")
print(f"P90 Predito: {p90_pred:.2f} ms")
print(f"Erro Absoluto no P90: {p90_error_abs:.2f} ms (Meta < 15ms)")

if mae < 15 and mape < 0.05 and p90_error_abs < 15:
    print("\nSUCESSO: O modelo atende aos critérios refinados de MAE, MAPE e P90.")
else:
    print("\nFALHA: O modelo não atende a todos os critérios refinados.")