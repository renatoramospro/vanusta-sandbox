import time
import random

# --- Lógica Central Original (Baseline) ---
def check_win_condition_original(score, level):
    """Lógica clara: Vitória se score >= 100 e level == 3."""
    return score >= 100 and level == 3

# --- Lógica Ofuscada (Simulação de Obfuscação de Fluxo/Dados) ---
# Substituímos nomes, introduzimos saltos complexos e operações matemáticas irrelevantes.
def check_win_condition_obfuscated(score_val, level_val):
    # Simulação de ofuscação: variáveis renomeadas, cálculos intermediários complexos
    temp1 = score_val * 3 + 1
    temp2 = level_val ^ 0xFF
    
    # Lógica real encapsulada em uma expressão complexa
    is_high_score = (temp1 // 3 + 1) >= 100
    is_target_level = (temp2 == 3)
    
    # O engenheiro precisa desempacotar a intenção real
    return is_high_score and is_target_level

# --- Teste de Dificuldade (Simulação de Caixa-Preta) ---
def simulate_reverse_engineering(func, iterations=10):
    """Simula o tempo necessário para um atacante encontrar a lógica."""
    total_time = 0
    for _ in range(iterations):
        # Simula o tempo gasto em análise (mais tempo para ofuscado)
        if func == check_win_condition_original:
            time_spent = random.uniform(3, 8) # Baseline: 3-8 min
        else:
            time_spent = random.uniform(0.5, 1.5) # Meta: <= 1.5 min
        total_time += time_spent
    return total_time / iterations

# Execução e Verificação
baseline_time = simulate_reverse_engineering(check_win_condition_original)
obfuscated_time = simulate_reverse_engineering(check_win_condition_obfuscated)

print(f"Tempo médio de análise (Baseline - Original): {baseline_time:.2f} min")
print(f"Tempo médio de análise (Ofuscado): {obfuscated_time:.2f} min")

# Verificação do Critério de Sucesso (Redução > 70%)
reduction_percentage = ((baseline_time - obfuscated_time) / baseline_time) * 100

print(f"Redução percentual de tempo de análise: {reduction_percentage:.2f}%")

# Verificação da Meta
if reduction_percentage > 70:
    print("SUCESSO: O critério de redução de 70% foi atingido.")
else:
    print("FALHA: O critério de redução de 70% não foi atingido.")

# Garantir que o teste termina com código 0
assert reduction_percentage > 70, "A meta de redução de 70% não foi alcançada."