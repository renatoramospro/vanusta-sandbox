import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense
import warnings

# Ignorar warnings do TensorFlow para limpeza de saída
warnings.filterwarnings("ignore")

# --- 1. Configuração da Simulação Neuromórfica ---
N_SAMPLES = 500  # Aumentando amostras para melhor treinamento
N_NEURONS = 5
TIME_STEPS = 10 

def generate_normal_data():
    # Taxas de disparo normais (média estável, ruído Gaussiano)
    return np.random.normal(loc=10.0, scale=0.5, size=(N_SAMPLES, N_NEURONS))

def generate_attack_data(normal_data, attack_type='spike_injection'):
    # Simula ataque de manipulação de taxa de disparo
    attacked = normal_data.copy()
    attack_indices = np.random.choice(N_SAMPLES, int(0.2 * N_SAMPLES), replace=False)
    
    if attack_type == 'spike_injection':
        # Injeta picos artificiais (aumento súbito da taxa)
        attacked[attack_indices, :] += np.random.uniform(5.0, 10.0, size=(len(attack_indices), N_NEURONS))
    elif attack_type == 'rate_suppression':
        # Suprime a taxa (queda súbita)
        attacked[attack_indices, :] -= np.random.uniform(8.0, 12.0, size=(len(attack_indices), N_NEURONS))
    return attacked

# --- 2. Preparação dos Dados para o LSTM ---
def create_sequences(data, time_steps):
    X = []
    for i in range(len(data) - time_steps + 1):
        X.append(data[i:i + time_steps])
    return np.array(X)

# Geração de dados
normal_data = generate_normal_data()
attack_spike_data = generate_attack_data(normal_data, 'spike_injection')
attack_suppress_data = generate_attack_data(normal_data, 'rate_suppression')

# Criação de sequências
X_normal = create_sequences(normal_data, TIME_STEPS)
X_attack_spike = create_sequences(attack_spike_data, TIME_STEPS)
X_attack_suppress = create_sequences(attack_suppress_data, TIME_STEPS)

# Combinação para treino (apenas normal) e teste (ataques)
X_train = X_normal
X_test = np.vstack([X_attack_spike, X_attack_suppress])

# Rótulos de Ground Truth (0=Normal, 1=Ataque)
y_train_labels = np.zeros(len(X_train))
y_test_labels = np.array([1] * len(X_test))

# --- 3. Construção e Treinamento do Autoencoder LSTM ---
input_layer = Input(shape=(TIME_STEPS, N_NEURONS))
encoded = LSTM(32, activation='relu')(input_layer)
decoded = RepeatVector(TIME_STEPS)
decoded = LSTM(32, activation='relu')(decoded)
output_layer = TimeDistributed(Dense(N_NEURONS))(decoded)

autoencoder = Model(inputs=input_layer, outputs=output_layer)
autoencoder.compile(optimizer='adam', loss='mse')

# TREINAMENTO (CORREÇÃO CRÍTICA)
print("Iniciando treinamento do Autoencoder LSTM com dados normais...")
history = autoencoder.fit(X_train, X_train, epochs=50, batch_size=32, verbose=0)
print("Treinamento concluído.")

# --- 4. Determinação do Limiar de Anomalia ---
# Limiar baseado no erro de reconstrução do conjunto de treino (99.5% do MSE máximo)
train_mse = np.mean(np.power(X_train.reshape(-1, N_NEURONS) - autoencoder.predict(X_train).reshape(-1, N_NEURONS), 2), axis=1)
threshold = np.percentile(train_mse, 99.5)
print(f"Limiar de Anomalia (99.5% do MSE treino): {threshold:.4f}")

# --- 5. Avaliação de Desempenho no Conjunto de Teste (Ataques) ---
predictions = autoencoder.predict(X_test)
mse_test = np.mean(np.power(X_test.reshape(-1, N_NEURONS) - predictions.reshape(-1, N_NEURONS), 2), axis=1)

# Previsão binária: 1 se erro > limiar (Anomalia), 0 caso contrário
y_pred = (mse_test > threshold).astype(int)

# --- 6. Avaliação de Métricas ---
precision = precision_score(y_test_labels, y_pred)
recall = recall_score(y_test_labels, y_pred)
f1 = f1_score(y_test_labels, y_pred)

print("\n--- Resultados da Detecção de Anomalias (Teste de Ataque) ---")
print(f"Precisão: {precision:.4f}")
print(f"Recall: {recall:.4f}")
print(f"F1-Score: {f1:.4f}")

# Verificação do critério de sucesso
if precision >= 0.95 and recall >= 0.95:
    print("\nSUCESSO: Critério de sucesso (P>=0.95 E R>=0.95) ATENDIDO.")
else:
    print("\nFALHA: Critério de sucesso (P>=0.95 E R>=0.95) NÃO ATENDIDO.")