import random
import math

# --- Funções Auxiliares ---
def percentile(data, p):
    """Calcula o percentil p de uma lista de dados."""
    data_sorted = sorted(data)
    k = (len(data_sorted) - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return data_sorted[int(k)]
    return data_sorted[int(f)] * (c - f) + data_sorted[int(c)] * (f - int(k))

def mean_squared_error(y_true, y_pred):
    """Calcula o Erro Quadrático Médio."""
    return sum([(t - p)**2 for t, p in zip(y_true, y_pred)]) / len(y_true)

def mean_absolute_percentage_error(y_true, y_pred):
    """Calcula o MAPE."""
    # Evita divisão por zero, embora custos reais sejam > 0
    return sum(abs((t - p) / t) for t, p in zip(y_true, y_pred) if t != 0) / len(y_true)

# --- 1. Simulação de Dados (Ground Truth) ---
random.seed(42)
N_SAMPLES = 1000

# Features simuladas
carga_req_s = [random.uniform(10, 500) for _ in range(N_SAMPLES)]
num_nos = [random.randint(3, 10) for _ in range(N_SAMPLES)]
fator_repl = [random.uniform(2, 5) for _ in range(N_SAMPLES)]
topologia = [random.randint(0, 1) for _ in range(N_SAMPLES)] # 0=Local, 1=Remoto/Lento

# Target simulado (Custo de Transação - ms) - Incluindo não-linearidade e stragglers
true_costs = []
for i in range(N_SAMPLES):
    # Relação não-linear: Custo cresce exponencialmente com carga alta e com topologia remota
    base_cost = 5 + 0.005 * carga_req_s[i]**1.1 + 1 * num_nos[i] + 2 * fator_repl[i]
    # Impacto da topologia remota (straggler/quorum lento)
    cost_factor = 1 + topologia[i] * (1 + (carga_req_s[i] / 500) * 0.5)
    cost = base_cost * cost_factor
    # Ruído gaussiano (ruído de medição)
    noise = random.gauss(0, 3)
    true_costs.append(cost + noise)

# --- 2. Simulação de Treinamento (Gradiente Descendente Simplificado) ---
# Definimos a função preditiva a ser aprendida: C_pred = B0 + B1*Carga^1.1 + B2*Nós + B3*Repl + B4*Topo
# Coeficientes verdadeiros (para referência): B0=5, B1=0.005, B2=1, B3=2, B4=1.5 (aproximado)
# Inicializamos coeficientes aleatoriamente (simulando o início do treino)
B = [random.uniform(0, 1) for _ in range(5)]
LEARNING_RATE = 0.0001
N_EPOCHS = 5000

def predict(features, B):
    """Calcula a previsão usando os coeficientes B."""
    carga_pow = features['carga']**1.1
    return B[0] + B[1] * carga_pow + B[2] * features['nos'] + B[3] * features['repl'] + B[4] * features['topo']

# Treinamento
for epoch in range(N_EPOCHS):
    total_error_gradient = 0
    for i in range(N_SAMPLES):
        features = {'carga': carga_req_s[i], 'nos': num_nos[i], 'repl': fator_repl[i], 'topo': topologia[i]}
        y_pred_i = predict(features, B)
        error = y_pred_i - true_costs[i]
        
        # Cálculo simplificado do gradiente (derivadas parciais)
        grad_B0 = error
        grad_B1 = error * (0.005 * carga_req_s[i]**0.1) # Derivada de Carga^1.1
        grad_B2 = error * 1
        grad_B3 = error * 2
        grad_B4 = error * (1 + (carga_req_s[i] / 500) * 0.5) # Derivada do fator de custo da topologia
        
        # Atualização dos pesos
        B[0] -= LEARNING_RATE * grad_B0
        B[1] -= LEARNING_RATE * grad_B1
        B[2] -= LEARNING_RATE * grad_B2
        B[3] -= LEARNING_RATE * grad_B3
        B[4] -= LEARNING_RATE * grad_B4
        
    # Monitoramento (opcional)
    if epoch % 1000 == 0:
        current_mae = sum(abs(t - predict({'carga': carga_req_s[i], 'nos': num_nos[i], 'repl': fator_repl[i], 'topo': topologia[i]}, B)) for i, t in enumerate(true_costs)) / N_SAMPLES
        # print(f"Epoch {epoch}: MAE = {current_mae:.2f}")


# --- 3. Avaliação Final ---
y_pred_final = [predict({'carga': carga_req_s[i], 'nos': num_nos[i], 'repl': fator_repl[i], 'topo': topologia[i]}, B) for i in range(N_SAMPLES)]

mae = sum(abs(t - p) for t, p in zip(true_costs, y_pred_final)) / N_SAMPLES
mape = mean_absolute_percentage_error(true_costs, y_pred_final)
p90_real = percentile(true_costs, 90)
p90_pred = percentile(y_pred_final, 90)
p90_error_abs = abs(p90_real - p90_pred)

print(f"--- Resultados da Simulação (Modelo Treinado) ---")
print(f"MAE (Erro Absoluto Médio): {mae:.2f} ms (Meta < 15ms)")
print(f"MAPE (Erro Relativo Médio): {mape*100:.2f}% (Meta < 5%)")
print(f"P90 Real: {p90_real:.2f} ms")
print(f"P90 Predito: {p90_pred:.2f} ms")
print(f"Erro Absoluto no P90: {p90_error_abs:.2f} ms (Meta < 15ms)")

if mae < 15 and mape < 0.05 and p90_error_abs < 15:
    print("\nSUCESSO: O modelo atende aos critérios refinados de MAE, MAPE e P90.")
else:
    print("\nFALHA: O modelo não atende a todos os critérios refinados.")