import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense

# --- 1. Configuração da Simulação Neuromórfica ---
# Simulação de taxa de disparo (ex: 100 amostras de tempo, 5 neurônios)
N_SAMPLES = 100
N_NEURONS = 5
TIME_STEPS = 10 # Janela de tempo para o LSTM

def generate_normal_data():
    # Taxas de disparo normais (média estável, ruído Gaussiano)
    return np.random.normal(loc=10.0, scale=0.5, size=(N_SAMPLES, N_NEURONS))

def generate_attack_data(normal_data, attack_type='spike_injection'):
    # Simula ataque de manipulação de taxa de disparo
    attacked = normal_data.copy()
    if attack_type == 'spike_injection':
        # Injeta picos artificiais (aumento súbito da taxa) em 20% dos pontos
        attack_indices = np.random.choice(N_SAMPLES, int(0.2 * N_SAMPLES), replace=False)
        attacked[attack_indices, :] += np.random.uniform(5.0, 10.0, size=(len(attack_indices), N_NEURONS))
    elif attack_type == 'rate_suppression':
        # Suprime a taxa (queda súbita)
        attack_indices = np.random.choice(N_SAMPLES, int(0.2 * N_SAMPLES), replace=False)
        attacked[attack_indices, :] -= np.random.uniform(8.0, 12.0, size=(len(attack_indices), N_NEURONS))
    return attacked

# --- 2. Preparação dos Dados para o LSTM ---
def create_sequences(data, time_steps):
    X = []
    y = []
    for i in range(len(data) - time_steps + 1):
        # Janela de entrada (time_steps)
        seq = data[i:(i + time_steps)]
        X.append(seq)
        # Rótulo: 0=Normal, 1=Ataque (simplificado para este teste)
        # Nota: Em detecção de anomalias, o rótulo é inferido pela reconstrução,
        # mas para testar métricas de classificação, precisamos de um rótulo conhecido.
        # Vamos usar um rótulo binário simples para o teste de métricas.
        y.append(0) # Simplificação: o modelo é treinado apenas em dados normais
    return np.array(X), np.array(y)

# Gerar conjuntos de dados
normal_data_full = generate_normal_data()
attack_spike_data = generate_attack_data(normal_data_full, 'spike_injection')
attack_suppress_data = generate_attack_data(normal_data_full, 'rate_suppression')

# Criar sequências (usaremos apenas dados normais para treinamento do Autoencoder)
X_train, _ = create_sequences(normal_data_full, TIME_STEPS)

# Criar conjuntos de teste (mistura de normal e ataques)
X_test_normal, _ = create_sequences(normal_data_full, TIME_STEPS)[0]
X_test_attack_spike, _ = create_sequences(attack_spike_data, TIME_STEPS)[0]
X_test_attack_suppress, _ = create_sequences(attack_suppress_data, TIME_STEPS)[0]

# Combinar testes para avaliação
X_test_combined = np.vstack([X_test_normal, X_test_attack_spike, X_test_attack_suppress])
# Rótulos verdadeiros: 0=Normal, 1=Ataque (para métricas)
y_true = np.array([len(X_test_normal)] + [len(X_test_attack_spike)] + [len(X_test_attack_suppress)])
y_true = np.concatenate([np.zeros(len(X_test_normal)), np.ones(len(X_test_attack_spike)), np.ones(len(X_test_attack_suppress))])


# --- 3. Construção e Treinamento do Autoencoder LSTM ---
input_layer = Input(shape=(TIME_STEPS, N_NEURONS))
encoded = LSTM(64, activation='relu')(input_layer)
decoded = RepeatVector(TIME_STEPS)
decoded = LSTM(64, activation='relu')(decoded)
output_layer = TimeDistributed(Dense(N_NEURONS))(decoded)

autoencoder = Model(inputs=input_layer, outputs=output_layer)
autoencoder.compile(optimizer='adam', loss='mae')

# Treinamento apenas com dados normais
history = autoencoder.fit(X_train, X_train, epochs=50, batch_size=32, verbose=0)

# --- 4. Detecção de Anomalias (Erro de Reconstrução) ---
# Calcular o erro de reconstrução no conjunto de teste
predictions = autoencoder.predict(X_test_combined)
mse = np.mean(np.power(X_test_combined.reshape(-1, N_NEURONS), 2) - predictions.reshape(-1, N_NEURONS)**2, axis=(1, 2))

# Definir limiar (ex: 99.5% do MSE máximo visto no treino)
threshold = np.mean(history.history['loss']) * 3.0 # Limiar heurístico baseado no treino normal

# Previsão binária: 1 se erro > limiar (Anomalia), 0 caso contrário
y_pred = (mse > threshold).astype(int)

# --- 5. Avaliação de Desempenho ---
precision = precision_score(y_true, y_pred)
recall = recall_score(y_true, y_pred)
f1 = f1_score(y_true, y_pred)

print(f"--- Resultados da Detecção de Anomalias ---")
print(f"Precisão: {precision:.4f}")
print(f"Recall: {recall:.4f}")
print(f"F1-Score: {f1:.4f}")

# Verificação do critério de sucesso
if precision >= 0.95 and recall >= 0.95:
    print("\nSUCESSO: Critério de sucesso (P>=0.95 E R>=0.95) ATENDIDO.")
else:
    print("\nFALHA: Critério de sucesso (P>=0.95 E R>=0.95) NÃO ATENDIDO.")