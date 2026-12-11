# Implementação sem dependências externas (NumPy)
# Usando apenas bibliotecas padrão do Python

# Simulação de dados de SAOD ao longo do tempo (em janelas de 1ns)
# Assinatura: [Potência_1310, Polarizacao_X, Polarizacao_Y]
# Tempo: 0ns, 1ns, 2ns, 3ns, 4ns, 5ns
normal_data = [
    [1.0, 0.5, 0.5],
    [1.01, 0.51, 0.51],
    [1.02, 0.52, 0.52],
    [1.03, 0.53, 0.53],
    [1.04, 0.54, 0.54],
    [1.05, 0.55, 0.55]
]

attack_data = [
    [1.0, 0.5, 0.5],
    [2.5, 0.9, 0.1],  # Pico rápido
    [1.2, 0.6, 0.6],  # Retorno rápido
    [1.1, 0.61, 0.61],
    [1.11, 0.62, 0.62],
    [1.12, 0.63, 0.63]
]

def exponential_moving_average(data_series, alpha=0.2):
    """Aplica Média Móvel Exponencial (MME) para suavizar ruído."""
    if not data_series:
        return []
    
    # Inicializa com o primeiro ponto
    ema = [data_series[0][1]] # Focando apenas na Polarização X
    
    for i in range(1, len(data_series)):
        # EMA = alpha * valor_atual + (1 - alpha) * EMA_anterior
        smoothed_value = alpha * data_series[i][1] + (1 - alpha) * ema[-1]
        ema.append(smoothed_value)
        
    return ema

def calculate_temporal_derivative_std(data_series):
    """Calcula a taxa de variação (derivada discreta) após suavização."""
    # 1. Suaviza os dados de Polarização X
    smoothed = exponential_moving_average(data_series)
    
    # 2. Calcula a diferença entre pontos adjacentes
    derivatives = []
    for i in range(len(smoothed) - 1):
        diff = smoothed[i+1] - smoothed[i]
        derivatives.append(diff)
    return derivatives

# Teste de diferenciação
deriv_normal = calculate_temporal_derivative_std(normal_data)
deriv_attack = calculate_temporal_derivative_std(attack_data)

# Critério de Detecção: Se a taxa de variação exceder um limiar (ex: 0.1, ajustado para dados suavizados)
THRESHOLD = 0.1
is_attack_normal = any(abs(d) > THRESHOLD for d in deriv_normal)
is_attack_attack = any(abs(d) > THRESHOLD for d in deriv_attack)

# Resultado Observável
print(f"Derivadas (Normal): {[f'{d:.3f}' for d in deriv_normal]}")
print(f"Derivadas (Ataque): {[f'{d:.3f}' for d in deriv_attack]}")
print(f"Detecção em Cenário Normal (Falso Positivo?): {is_attack_normal}")
print(f"Detecção em Cenário Ataque (Falso Negativo?): {is_attack_attack}")

# Verificação de sucesso (Esperado: Normal=False, Ataque=True)
assert not is_attack_normal, "Falha: Falso Positivo em variação lenta (Ruído)."
assert is_attack_attack, "Falha: Falso Negativo em ataque rápido."
print("\nTeste de diferenciação temporal robusto bem-sucedido.")