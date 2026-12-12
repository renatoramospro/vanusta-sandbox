import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense
from sklearn.model_selection import train_test_split

# 1. Simulação de Dados (Comportamento Normal vs. Ataque Lógico)
# Assumimos um vetor de características de memória (e.g., 10 parâmetros de operação)
N_SAMPLES = 1000
FEATURE_DIM = 10

# Dados Normais (Distribuição Gaussiana centrada)
X_normal = np.random.normal(loc=0.0, scale=0.5, size=(N_SAMPLES, FEATURE_DIM)).astype('float32')

# Dados de Ataque Lógico (Desvio significativo no padrão, e.g., alta variação em 3 features)
X_attack = np.random.normal(loc=2.0, scale=1.0, size=(100, FEATURE_DIM)).astype('float32')

# Concatenar para simular o conjunto de teste (embora o treinamento seja apenas em normal)
X_all = np.vstack([X_normal, X_attack])

# 2. Construção do Autoencoder
# Arquitetura simples: Input -> Encoder (5) -> Latent (3) -> Decoder (5) -> Output (10)
input_dim = FEATURE_DIM
encoding_dim = 3

input_layer = Input(shape=(input_dim,))
# Encoder
encoded = Dense(5, activation='relu')(input_layer)
latent = Dense(encoding_dim, activation='relu')(encoded)
# Decoder
decoded = Dense(5, activation='relu')(latent)
output_layer = Dense(input_dim, activation='linear')(decoded)

autoencoder = Model(inputs=input_layer, outputs=output_layer)
autoencoder.compile(optimizer='adam', loss='mse')

# 3. Treinamento APENAS com dados normais (Princípio da Detecção de Anomalias)
print("--- Treinando Autoencoder apenas com dados normais ---")
history = autoencoder.fit(X_normal, X_normal,
                          epochs=50,
                          batch_size=32,
                          shuffle=True,
                          validation_split=0.1,
                          verbose=0)
print("Treinamento concluído.")

# 4. Avaliação: Calcular Erro de Reconstrução (MSE)
# O limiar de anomalia é baseado no erro médio dos dados normais
normal_predictions = autoencoder.predict(X_normal)
normal_mse = np.mean(np.power(X_normal - normal_predictions, 2), axis=1)
threshold = np.mean(normal_mse) + 2 * np.std(normal_mse) # Limiar estatístico (média + 2*std)

print(f"\n--- Avaliação de Detecção ---")
print(f"MSE Médio em Dados Normais (Base para Limiar): {np.mean(normal_mse):.4f}")
print(f"Limiar de Anomalia Definido (Média + 2*Std): {threshold:.4f}")

# Testar os dados de ataque
attack_predictions = autoencoder.predict(X_attack)
attack_mse = np.mean(np.power(X_attack - attack_predictions, 2), axis=1)

# Contagem de detecções
detected_attacks = np.sum(attack_mse > threshold)
total_attacks = len(X_attack)

# Resultado Observável
print(f"\nTotal de ataques simulados: {total_attacks}")
print(f"Ataques detectados acima do limiar: {detected_attacks}")

# Verificação de sucesso (simulado, pois o conjunto é puro)
if detected_attacks == total_attacks:
    print("\nSUCESSO: O modelo detectou todos os cenários de ataque simulados.")
else:
    print("\nFALHA: O modelo não detectou todos os cenários de ataque simulados.")