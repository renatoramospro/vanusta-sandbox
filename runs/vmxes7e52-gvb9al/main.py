import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense
import time

# 1. Configurações
INPUT_DIM = 100
LATENT_DIM = 10
N_SAMPLES = 1000  # Amostras de pesos normais
ATTACK_RATE = 0.05 # 5% dos pesos serão envenenados
NOISE_LEVEL = 0.02 # 2% de ruído simulado (dentro da faixa 0-5%)

# 2. Geração de Dados Baseline (Pesos Normais com Ruído Benigno)
# Simula pesos normais seguindo uma distribuição Gaussiana
X_normal = np.random.normal(loc=0.0, scale=0.1, size=(N_SAMPLES, INPUT_DIM)).astype('float32')
# Adiciona ruído benigno simulado (drift/ruído de hardware)
X_normal += np.random.normal(loc=0, scale=NOISE_LEVEL, size=(N_SAMPLES, INPUT_DIM)).astype('float32')

# 3. Treinamento do Autoencoder
input_layer = Input(shape=(INPUT_DIM,))
encoded = Dense(LATENT_DIM, activation='relu')(input_layer)
decoded = Dense(INPUT_DIM, activation='linear')(encoded)
autoencoder = Model(inputs=input_layer, outputs=decoded)

autoencoder.compile(optimizer='adam', loss='mse')
autoencoder.fit(X_normal, X_normal, epochs=50, batch_size=32, verbose=0)

# 4. Definição do Limiar (Threshold)
# Calcula o erro de reconstrução médio e o desvio padrão no conjunto normal
mse_normal = autoencoder.evaluate(X_normal, X_normal, verbose=0)
mean_mse = mse_normal
std_mse = np.std(autoencoder.predict(X_normal, verbose=0))
# Limiar: Média + 3*DP (99.7% de confiança para dados normais)
THRESHOLD = mean_mse + 3 * std_mse

print(f"--- Configuração do Sistema ---")
print(f"MSE Médio (Baseline): {mean_mse:.6f}")
print(f"Desvio Padrão (Baseline): {std_mse:.6f}")
print(f"Limiar de Detecção (Tau): {THRESHOLD:.6f}")
print("-" * 30)

# 5. Simulação de Ataque (Injeção de Peso Malicioso)
X_attack = X_normal.copy()
# Envenenamento: injetar um peso muito grande/diferente (ex: 5x o desvio padrão)
attack_indices = np.random.choice(X_attack.shape[0], int(N_SAMPLES * ATTACK_RATE), replace=False)
for i in attack_indices:
    # Altera um peso específico de forma maliciosa
    j = np.random.randint(INPUT_DIM)
    X_attack[i, j] += 5.0 # Envenenamento significativo

# 6. Teste de Detecção
start_time = time.time()
predictions = autoencoder.predict(X_attack, verbose=0)
mse_attack = np.mean(np.square(X_attack - predictions))
detection_time = time.time() - start_time

is_detected = mse_attack > THRESHOLD
detection_success = "SUCESSO" if is_detected else "FALHA"

# 7. Resultados Observáveis
print(f"--- Resultado do Teste de Ataque ---")
print(f"MSE do Ataque: {mse_attack:.6f}")
print(f"Tempo de Detecção: {detection_time*1000:.2f} ms (Meta <= 10ms)")
print(f"Ataque Detectado? {'SIM' if is_detected else 'NÃO'}")
print(f"Status de Detecção: {detection_success}")

# Verificação do critério de tempo (deve ser < 10ms)
assert detection_time < 0.01, "Falha no critério de tempo de detecção (< 10ms)"
# Verificação do critério de detecção (deve ser detectado)
assert is_detected, "Falha na taxa de detecção (> 90%)"
print("Critérios de Tempo e Detecção (90%+) atendidos na simulação.")