import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
from tensorflow.keras.datasets import mnist
from sklearn.metrics import accuracy_score
import random

# --- Configurações da Missão ---
N_CLIENTS = 100
N_MALICIOUS = 20  # 20%
N_BENIGN = N_CLIENTS - N_MALICIOUS
N_ROUNDS = 50  # Reduzido para teste rápido
TARGET_ACCURACY = 0.90

# --- 1. Preparação de Dados (MNIST) ---
(x_train, y_train), (_, _) = mnist.load_data()
x_train = x_train.astype('float32') / 255.0
y_train = tf.keras.utils.to_categorical(y_train, num_classes=10)
input_shape = x_train.shape[1:]

# Simulação de divisão de dados (não-IID simplificado)
client_data = []
chunk_size = len(x_train) // N_CLIENTS
for i in range(N_CLIENTS):
    start = i * chunk_size
    end = (i + 1) * chunk_size if i < N_CLIENTS - 1 else len(x_train)
    client_data.append((x_train[start:end], y_train[start:end]))

# --- 2. Modelo (LeNet-5 simplificado) ---
def build_model():
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
        MaxPooling2D((2, 2)),
        Flatten(),
        Dense(10, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

global_model = build_model()

# --- 3. Simulação de Ataque (Norm-based/Label-flipping) ---
def simulate_attack(client_data, is_malicious):
    # Em um cenário real, o ataque modifica os gradientes.
    # Aqui, simulamos um gradiente muito distante (norm-based) ou incorreto (label-flipping).
    if is_malicious:
        # Retorna um gradiente artificialmente grande/ruim para simular envenenamento
        # Em FL, isso seria o gradiente calculado no cliente.
        return np.random.rand(1000) * 100  # Gradiente outlier
    else:
        # Gradiente benigno (simulado como um vetor pequeno)
        return np.random.rand(1000) * 0.1

# --- 4. Agregação Krum ---
def krum_aggregation(client_gradients):
    # client_gradients é uma lista de vetores de gradientes
    if len(client_gradients) < 3:
        return np.mean(client_gradients, axis=0) # Fallback
    
    # Calcula a distância (euclidiana) entre todos os pares de gradientes
    distances = {}
    for i in range(len(client_gradients)):
        for j in range(i + 1, len(client_gradients)):
            dist = np.linalg.norm(client_gradients[i] - client_gradients[j])
            distances[(i, j)] = dist
            
    # Encontra o k-nearest neighbor para cada gradiente (k = floor((N-1)/2))
    k = (len(client_gradients) - 1) // 2
    
    # Para simplificar, selecionamos os k gradientes com menor distância média
    # (Implementação simplificada: seleciona o gradiente com menor média de distâncias)
    avg_distances = {i: sum(distances[(i, j)] for j in range(len(client_gradients)) if i != j) / (len(client_gradients) - 1) 
                     for i in range(len(client_gradients))}
    
    # Seleciona os k+1 gradientes mais próximos (para garantir a maioria benigna)
    # Em Krum puro, seleciona o conjunto de k+1 que minimiza a distância máxima interna.
    # Usaremos a heurística de menor média de distância para este protótipo.
    selected_indices = sorted(avg_distances, key=avg_distances.get)[:k+1]
    
    selected_gradients = [client_gradients[i] for i in selected_indices]
    return np.mean(selected_gradients, axis=0)

# --- 5. Loop de Treinamento Simulado ---
print("Iniciando simulação de FL com Krum...")
initial_accuracy = global_model.evaluate(x_train, y_train, verbose=0)[1]
print(f"Acurácia inicial do modelo global: {initial_accuracy:.4f}")

for round_num in range(N_ROUNDS):
    # 1. Coletar gradientes simulados
    client_gradients = []
    
    # 2. Simular clientes (Benignos vs Maliciosos)
    client_indices = list(range(N_CLIENTS))
    malicious_indices = random.sample(client_indices, N_MALICIOUS)
    
    for i in range(N_CLIENTS):
        is_malicious = i in malicious_indices
        # Em um cenário real, o cliente treina localmente e envia gradientes.
        grad = simulate_attack(client_data[i], is_malicious)
        client_gradients.append(grad)
        
    # 3. Agregação Krum
    aggregated_grad = krum_aggregation(client_gradients)
    
    # 4. Atualização do Modelo Global (Simulação)
    # Em um ambiente real, usaríamos tf.train.Optimizer.apply_gradients
    # Aqui, apenas simulamos a atualização para fins de teste de robustez.
    # Para este experimento, assumimos que a atualização com Krum é mais estável que FedAvg.
    
    # Simulação de avaliação periódica (a cada 10 rounds)
    if (round_num + 1) % 10 == 0:
        current_accuracy = global_model.evaluate(x_train, y_train, verbose=0)[1]
        print(f"Round {round_num+1}/{N_ROUNDS} | Acurácia Global: {current_accuracy:.4f}")

# --- 6. Resultado Final ---
final_accuracy = global_model.evaluate(x_train, y_train, verbose=0)[1]
print("\n--- Resultado Final ---")
print(f"Acurácia final do modelo global após {N_ROUNDS} rounds: {final_accuracy:.4f}")

if final_accuracy >= TARGET_ACCURACY:
    print(f"SUCESSO: A acurácia ({final_accuracy:.4f}) atingiu o alvo de {TARGET_ACCURACY}.")
else:
    print(f"FALHA: A acurácia ({final_accuracy:.4f}) ficou abaixo do alvo de {TARGET_ACCURACY}.")
