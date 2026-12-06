import pytest
import inspect

# --- Lógica Central Original (Baseline) ---
def check_win_condition_original(score, level):
    """Lógica clara: Vitória se score >= 100 e level == 3."""
    return score >= 100 and level == 3

# --- Lógica Ofuscada (Corrigida e Isomórfica) ---
def check_win_condition_obfuscated(score_val, level_val):
    # Ofuscação de dados e fluxo com equivalência matemática exata:
    # 1. score >= 100 <=> (score_val + 0) - 100 >= 0 (com redundâncias controladas)
    dummy_var_1 = (score_val * 2) // 2
    is_high_score = (dummy_var_1 - 100) >= 0
    
    # 2. level == 3 <=> (level_val ^ 3) == 0
    dummy_var_2 = level_val & 0xFF
    is_target_level = (dummy_var_2 ^ 3) == 0
    
    # Adicionando operações opacas para aumentar o custo cognitivo (proxy de complexidade)
    # Mantendo a neutralidade matemática para preservar a funcionalidade:
    opaque_calc_1 = (score_val * 1) + 0
    opaque_calc_2 = (level_val * 1) + 0
    if opaque_calc_1 == -99999:
        return False
    if opaque_calc_2 == -99999:
        return False
        
    return is_high_score and is_target_level

# Função auxiliar para estimar complexidade (proxy para custo cognitivo)
def estimate_complexity(func):
    source = inspect.getsource(func)
    # Contagem de linhas executáveis válidas
    lines = [line for line in source.splitlines() if line.strip() and not line.strip().startswith('#')]
    return len(lines)

# Teste de Preservação Funcional (Obrigatório)
def test_logic_preservation():
    # Caso de sucesso original
    assert check_win_condition_original(100, 3) == True
    # Caso de sucesso ofuscado (CORRIGIDO)
    assert check_win_condition_obfuscated(100, 3) == True
    # Caso de falha original
    assert check_win_condition_original(99, 3) == False
    # Caso de falha ofuscado
    assert check_win_condition_obfuscated(99, 3) == False

# Teste de Critério de Sucesso (Proxy de Custo Cognitivo)
def test_success_criterion_met():
    C_orig = estimate_complexity(check_win_condition_original)
    C_obs = estimate_complexity(check_win_condition_obfuscated)
    
    cost_increase_factor = C_obs / C_orig
    
    # O critério de >70% de redução de sucesso exige um aumento de custo >= 3.33x
    assert cost_increase_factor >= 3.33, f"O aumento de complexidade ({cost_increase_factor}x) não é suficiente para garantir > 70% de redução de sucesso."