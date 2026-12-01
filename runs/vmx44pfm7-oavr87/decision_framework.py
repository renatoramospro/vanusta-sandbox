# Definição dos perfis (simplificado para demonstração)
TENANT_PROFILES = {
    "T1_Financeiro": {"S": 3, "C": 3, "P": 3, "D": 1}, # Alto S, Alto C, Alto P
    "T2_Startup": {"S": 1, "C": 1, "P": 1, "D": 3},   # Baixo S, Baixo C, Baixo P, Alto D
    "T3_GlobalCorp": {"S": 3, "C": 1, "P": 3, "D": 2}, # Alto S, Baixo C, Alto P
    "T4_Ecomm": {"S": 2, "C": 2, "P": 2, "D": 2}, # Médio em tudo
}

# Pontuações relativas dos modelos (1 a 3, 3 sendo o melhor para a métrica)
# Silo: (S=3, C=1, P=3, D=1)
# Pool: (S=1, C=3, P=2, D=3)
# Bridge: (S=2, C=2, P=2, D=2)
MODEL_SCORES = {
    "Silo": {"S": 3, "C": 1, "P": 3, "D": 1},
    "Pool": {"S": 1, "C": 3, "P": 2, "D": 3},
    "Bridge": {"S": 2, "C": 2, "P": 2, "D": 2}
}

# Pesos de Otimização (S=0.4, C=0.2, P=0.3, D=0.1) - Soma = 1.0
WEIGHTS = {"S": 0.4, "C": 0.2, "P": 0.3, "D": 0.1}

def calculate_score(profile, model):
    """Calcula a pontuação ponderada de um modelo para um perfil."""
    score = 0
    for metric in WEIGHTS:
        # Pondera o quanto o modelo atende a métrica, baseado no perfil
        # Simplificação: Se o perfil exige alto (3), e o modelo oferece alto (3), pontua bem.
        # Se o perfil exige baixo (1), e o modelo oferece alto (3), pontua mal.
        profile_val = profile.get(metric, 2)
        model_val = MODEL_SCORES[model].get(metric, 2)
        
        # Lógica de pontuação: (Modelo_Score - Perfil_Score) * Peso
        # Queremos que o modelo corresponda ao perfil.
        # Se perfil=3 e modelo=3 -> pontuação alta. Se perfil=1 e modelo=3 -> pontuação baixa.
        # Usamos a diferença absoluta normalizada para penalizar desvios.
        deviation = abs(model_val - profile_val)
        # Pontuação = (1 - (desvio / 2)) * Peso
        score += (1 - (deviation / 2.0)) * WEIGHTS[metric]
    return score

def select_optimal_model(profile_name):
    """Seleciona o modelo com a maior pontuação ponderada."""
    profile = TENANT_PROFILES.get(profile_name)
    if not profile:
        return "Perfil não encontrado."

    scores = {}
    for model in MODEL_SCORES:
        scores[model] = calculate_score(profile, model)

    # Encontra o modelo com a maior pontuação
    optimal_model = max(scores, key=scores.get)
    max_score = scores[optimal_model]

    # Justificativa
    justification = f"O modelo {optimal_model} foi escolhido pois maximiza a satisfação ponderada dos requisitos do perfil {profile_name} (Score: {max_score:.3f}). "
    
    return f"{justification} Detalhes: {scores}"

# --- Execução do Experimento ---
profile_to_test = "T1_Financeiro"
result = select_optimal_model(profile_to_test)
print(f"--- Teste para {profile_to_test} ---")
print(result)

# Teste de contraexemplo (Perfil que seria mal atendido por Pool)
profile_contra = "T1_Financeiro"
# Se o Pool fosse escolhido, o score seria baixo devido ao S=1 vs S_req=3
score_pool_t1 = calculate_score(TENANT_PROFILES[profile_contra], "Pool")
print(f"\nScore do Pool para {profile_contra} (Requisito Alto S): {score_pool_t1:.3f}")