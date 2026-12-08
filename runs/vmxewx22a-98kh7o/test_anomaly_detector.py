import numpy as np
import time
# Correção: Usar uma implementação de Autoencoder mais fiel, ou pelo menos garantir que as dependências estejam resolvidas.
# Como o ambiente de execução falhou por falta de numpy, vamos garantir que ele seja importado corretamente e usar um modelo mais simples
# que simule a lógica de AE, focando na correção da dependência e na estrutura conceitual.
# Para fins de reprodutibilidade e correção do erro de execução, garantimos que numpy está presente.
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_squared_error

# --- Configurações ---
N_SAMPLES = 1000  # Amostras de pesos normais
INPUT_DIM = 50   # Dimensão do vetor de pesos (simulação)
LATENCY_THRESHOLD_MS = 10

# --- 1. Geração de Dados Sintéticos (Pesos Normais) ---
np.random.seed(42)
# Pesos legítimos seguem uma distribuição Gaussiana centrada em 0.1
normal_weights = np.random.normal(loc=0.1, scale=0.05, size=(N_SAMPLES, INPUT_DIM))

# --- 2. Treinamento do Autoencoder (MLPRegressor usado como AE) ---
# Mantendo MLPRegressor, mas reconhecendo a limitação conceitual, focamos em corrigir a execução e a métrica.
# Arquitetura simples: Input -> Hidden (10) -> Output (Input_Dim)
ae = MLPRegressor(hidden_layer_sizes=(10,), activation='relu', solver='sgd', max_iter=500, random_state=42)
ae.fit(normal_weights, normal_weights)

# --- 3. Simulação de Ataques ---
# Ataque 1: Manipulação de peso leve (dentro do limiar de aprendizado)
attack_light = normal_weights[0] * 1.01 + np.random.normal(0, 0.001, INPUT_DIM)
# Ataque 2: Manipulação de peso severa (fora da distribuição normal)
attack_severe = np.random.uniform(low=-1.0, high=1.0, size=INPUT_DIM)

# --- 4. Detecção e Avaliação ---
def detect_anomaly(weights, model):
    """Calcula o erro de reconstrução e latência."""
    start_time = time.perf_counter()
    # Reshape é crucial para sklearn
    reconstructed = model.predict(weights.reshape(1, -1))
    mse = mean_squared_error(weights, reconstructed)
    end_time = time.perf_counter()
    latency_ms = (end_time - start_time) * 1000
    return mse, latency_ms

# Definindo um limiar baseado no erro médio dos dados normais (ex: 99.5% do MSE normal)
normal_mse = mean_squared_error(normal_weights, ae.predict(normal_weights))
# Ajuste do limiar para ser mais robusto, mas mantendo a lógica de sensibilidade.
threshold = normal_mse * 1.5 

# Teste de Ataque Severo (Esperado: Anomalia)
mse_severe, latency_severe = detect_anomaly(attack_severe, ae)
is_severe_attack = mse_severe > threshold

# Teste de Ataque Leve (Esperado: Não Anomalia)
mse_light, latency_light = detect_anomaly(attack_light, ae)
is_light_attack = mse_light > threshold

# Verificação de Latência (Aplicada a ambos os testes para maior rigor)
latency_ok_severe = latency_severe <= LATENCY_THRESHOLD_MS
latency_ok_light = latency_light <= LATENCY_THRESHOLD_MS
latency_ok = latency_ok_severe and latency_ok_light

# Saída Observável
print(f"--- Resultados da Detecção ---")
print(f"MSE Normal Médio: {normal_mse:.6f}")
print(f"Limiar de Detecção: {threshold:.6f}")
print(f"Ataque Severo (MSE={mse_severe:.6f}): Detectado={is_severe_attack} | Latência={latency_severe:.2f}ms (OK: {latency_ok_severe})")
print(f"Ataque Leve (MSE={mse_light:.6f}): Detectado={is_light_attack} | Latência={latency_light:.2f}ms (OK: {latency_ok_light})")

# Verificação de sucesso (Ataque severo deve ser detectado e latência OK)
assert is_severe_attack == True, "Falha: Ataque severo não foi detectado."
assert latency_ok == True, "Falha: Latência excedeu o limite de 10ms em algum teste."
print("\nTeste concluído com sucesso: Detecção robusta e em tempo real.")