import numpy as np

# Simulação de dados de SAOD ao longo do tempo (em janelas de 1ns)
# Assinatura: [Potência_1310, Polarizacao_X, Polarizacao_Y]
# Tempo: 0ns, 1ns, 2ns, 3ns, 4ns, 5ns
T = np.arange(6) * 1e-9

# Cenário 1: Operação Normal (Variação Lenta/Térmica)
# Pequenas flutuações estáveis
normal_data = np.array([
    [1.0, 0.5, 0.5],
    [1.01, 0.51, 0.51],
    [1.02, 0.52, 0.52],
    [1.03, 0.53, 0.53],
    [1.04, 0.54, 0.54],
    [1.05, 0.55, 0.55]
])

# Cenário 2: Ataque Rápido (Pulso de Injeção - Alta taxa de variação)
# Mudança brusca em 1ns e estabilização
attack_data = np.array([
    [1.0, 0.5, 0.5],
    [2.5, 0.9, 0.1],  # Pico rápido
    [1.2, 0.6, 0.6],  # Retorno rápido
    [1.1, 0.61, 0.61],
    [1.11, 0.62, 0.62],
    [1.12, 0.63, 0.63]
])

def calculate_temporal_derivative(data_series):
    """Calcula a taxa de variação (derivada discreta) para a polarização X."""
    # Usamos np.diff para calcular a diferença entre pontos adjacentes
    # O resultado tem N-1 pontos, representando a taxa entre T[i] e T[i+1]
    return np.diff(data_series[:, 1])

# Teste de diferenciação
deriv_normal = calculate_temporal_derivative(normal_data)
deriv_attack = calculate_temporal_derivative(attack_data)

# Critério de Detecção: Se a taxa de variação exceder um limiar (ex: 0.5), é ataque.
THRESHOLD = 0.5
is_attack_normal = np.any(np.abs(deriv_normal) > THRESHOLD)
is_attack_attack = np.any(np.abs(deriv_attack) > THRESHOLD)

# Resultado Observável
print(f"Taxa de variação média (Normal): {np.mean(np.abs(deriv_normal)):.3f}")
print(f"Taxa de variação média (Ataque): {np.mean(np.abs(deriv_attack)):.3f}")
print(f"Detecção em Cenário Normal (Falso Positivo?): {is_attack_normal}")
print(f"Detecção em Cenário Ataque (Falso Negativo?): {is_attack_attack}")

# Verificação de sucesso (Esperado: Normal=False, Ataque=True)
assert not is_attack_normal, "Falha: Falso Positivo em variação lenta."
assert is_attack_attack, "Falha: Falso Negativo em ataque rápido."
print("\nTeste de diferenciação temporal bem-sucedido.")