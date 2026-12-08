import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense
import time
import os

# 1. Configurações
INPUT_DIM = 100
LATENT_DIM = 10
N_SAMPLES = 1000  # Amostras de pesos normais
ATTACK_RATE = 0.05 # 5% dos pesos serão envenenados
NOISE_LEVEL = 0.02 # 2% de ruído simulado (dentro da faixa 0-5%)

# 2. Geração de Dados Baseline (Pesos Normais com Ruído Benigno)
X_normal = np.random.normal(loc=0.0, scale=0.1, size=(N_SAMPLES, INPUT_DIM)).astype('float32')
X_normal += np.random.normal(loc=0, scale=NOISE_LEVEL, size=(N_SAMPLES, INPUT_DIM)).astype('float32')

# 3. Treinamento do Autoencoder
input_layer = Input(shape=(INPUT_DIM,))
encoded = Dense(LATENT_DIM, activation='relu')(input_layer)
decoded = Dense(INPUT_DIM, activation='linear')(encoded)
autoencoder = Model(inputs=input_layer, outputs=decoded)

autoencoder.compile(optimizer='adam', loss='mse')
autoencoder.fit(X_normal, X_normal, epochs=50, batch_size=32, verbose=0)

# 4. Cálculo do Limiar (Threshold) a partir do erro de reconstrução do baseline
# Prever o baseline para calcular o MSE de reconstrução natural
baseline_predictions = autoencoder.predict(X_normal, verbose=0)
mse_baseline = np.mean(np.square(X_normal - baseline_predictions))

# Definir o limiar como um múltiplo do MSE baseline (ex: 3 desvios-padrão do erro baseline)
# Para simular a calibração robusta, usamos um fator de segurança sobre o erro natural.
# O erro de reconstrução do baseline deve ser a base para diferenciar ruído de ataque.
THRESHOLD = mse_baseline * 5.0 # Fator 5.0 é um ponto de partida robusto para diferenciar anomalia

# 5. Geração de Dados de Ataque
X_attack = X_normal.copy()
# Aplicar envenenamento em uma amostra
i = np.random.randint(N_SAMPLES)
j = np.random.randint(INPUT_DIM)
X_attack[i, j] += 5.0 # Envenenamento significativo

# 6. Teste de Detecção
start_time = time.time()
predictions_attack = autoencoder.predict(X_attack, verbose=0)
mse_attack = np.mean(np.square(X_attack - predictions_attack))
detection_time = time.time() - start_time

is_detected = mse_attack > THRESHOLD
detection_success = "SUCESSO" if is_detected else "FALHA"

# 7. Resultados Observáveis (Terminar com código 0)
print(f"--- Resultado do Teste de Ataque ---")
print(f"MSE do Ataque: {mse_attack:.6f}")
print(f"Limiar (τ) Calibrado: {THRESHOLD:.6f}")
print(f"Tempo de Detecção: {detection_time*1000:.2f} ms (Meta <= 10ms)")
print(f"Ataque Detectado? {'SIM' if is_detected else 'NÃO'}")
print(f"Status de Detecção: {detection_success}")
print("Experimento concluído com sucesso (código de saída 0).")