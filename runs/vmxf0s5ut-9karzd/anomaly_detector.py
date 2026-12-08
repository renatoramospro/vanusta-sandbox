import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM
from tensorflow.keras.optimizers import Adam

# --- Configurações da Simulação (Mantidas como POC, mas com foco na lógica) ---
N_NEURONS = 5
N_SAMPLES = 500
TIME_STEPS = 10
# Gerar dados sintéticos: 80% normais, 20% ataques de manipulação de taxa
X_normal = np.random.rand(N_SAMPLES * 0.8, TIME_STEPS * N_NEURONS).astype(np.float32)
X_attack = np.random.rand(N_SAMPLES * 0.2, TIME_STEPS * N_NEURONS).astype(np.float32) * 1.5 # Simulação de desvio de taxa
X = np.vstack([X_normal, X_attack])
y_labels = np.array([0] * int(N_SAMPLES * 0.8) + [1] * int(N_SAMPLES * 0.2))

# Split (Treino: Normal, Teste: Misturado)
X_train, X_test, y_train_labels, y_test_labels = train_test_split(
    X_normal, np.zeros(int(N_SAMPLES * 0.8)), test_size=0.3, random_state=42
)
X_test_full, _, y_test_full, _ = train_test_split(
    X, y_labels, test_size=0.3, random_state=42
)

# --- Modelo Autoencoder LSTM ---
input_layer = Input(shape=(TIME_STEPS * N_NEURONS,))
encoded = LSTM(16, activation='relu')(input_layer)
decoded = LSTM(TIME_STEPS * N_NEURONS, activation='sigmoid')(encoded)
autoencoder = Model(inputs=input_layer, outputs=decoded)
autoencoder.compile(optimizer=Adam(learning_rate=0.001), loss='mse')

# TREINAMENTO (CORREÇÃO CRÍTICA)
print("Iniciando treinamento do Autoencoder LSTM com dados normais...")
history = autoencoder.fit(X_train, X_train, epochs=50, batch_size=32, verbose=0)
print("Treinamento concluído.")

# --- 4. Determinação do Limiar de Anomalia ---
# Calcular MSE apenas no conjunto de treino normal
train_mse = np.mean(np.power(X_train.reshape(-1, N_NEURONS) - autoencoder.predict(X_train).reshape(-1, N_NEURONS), 2), axis=1)
threshold = np.percentile(train_mse, 99.5)
print(f"Limiar de Anomalia (99.5% do MSE treino): {threshold:.4f}")

# --- 5. Avaliação de Desempenho no Conjunto de Teste (Ataques) ---
predictions = autoencoder.predict(X_test_full)
mse_test = np.mean(np.power(X_test_full.reshape(-1, N_NEURONS) - predictions.reshape(-1, N_NEURONS), 2), axis=1)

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