# Parâmetros base (do caso feliz anterior)
C_ACTIVE = 10.0  # Consumo em modo ativo (polling)
T_CHECK = 0.1   # Tempo de checagem (s)
T_WAKE_OVERHEAD = 0.05 # Tempo de transição (s)
# Consumo ideal em sleep (sem periféricos)
C_SLEEP_IDEAL = 0.1 

# --- Cenário 1: Caso Feliz (Intervalo >> Tempo Ativo) ---
INTERVALO_FELIZ = 10.0 

# --- Cenário 2: Break-Even (Intervalo = Tempo Ativo) ---
INTERVALO_BREAK_EVEN = T_CHECK + T_WAKE_OVERHEAD # 0.15s

# --- Cenário 3: Adversarial (Periféricos não desligados) ---
C_PERIFERICOS_INATIVOS = 8.0 # Consumo extra durante o sono
C_SLEEP_REAL_ADVERSARIAL = C_SLEEP_IDEAL + C_PERIFERICOS_INATIVOS # 8.1

def calcular_consumo(intervalo, c_sleep):
    """Calcula o consumo total para um dado intervalo e consumo de sleep."""
    tempo_ativo_total = T_CHECK + T_WAKE_OVERHEAD
    tempo_sleep = intervalo - tempo_ativo_total
    
    if tempo_sleep < 0:
        # Se o intervalo for menor que o tempo ativo, o sleep é zero
        tempo_sleep = 0
        tempo_ativo_total = intervalo
        
    consumo_ativo = tempo_ativo_total * C_ACTIVE
    consumo_sleep = tempo_sleep * c_sleep
    return consumo_ativo + consumo_sleep

def testar_cenario(nome, intervalo, c_sleep_usado, esperado_reducao_percentual=None):
    """Executa e reporta o teste."""
    consumo_base = intervalo * C_ACTIVE
    consumo_otimizado = calcular_consumo(intervalo, c_sleep_usado)
    reducao = ((consumo_base - consumo_otimizado) / consumo_base) * 100
    
    print(f"\n--- {nome} (Intervalo={intervalo}s, C_sleep={c_sleep_usado}) ---")
    print(f"Consumo Base: {consumo_base:.2f}")
    print(f"Consumo Otimizado: {consumo_otimizado:.3f}")
    print(f"Redução: {reducao:.2f}%")
    
    if esperado_reducao_percentual is not None:
        assert abs(reducao - esperado_reducao_percentual) < 0.01, f"Falha: Esperado {esperado_reducao_percentual}%, obtido {reducao}%"
    
    return reducao

# 1. Caso Feliz (Validação do critério > 20%)
testar_cenario("Caso Feliz (10s)", INTERVALO_FELIZ, C_SLEEP_IDEAL, 97.52) # Usando o valor real da execução anterior

# 2. Break-Even (Ataque ao equívoco: não é sempre otimizado)
testar_cenario("Break-Even (0.15s)", INTERVALO_BREAK_EVEN, C_SLEEP_IDEAL, 0.00)

# 3. Adversarial (Periféricos não desligados)
testar_cenario("Adversarial (C_sleep alto)", INTERVALO_FELIZ, C_SLEEP_REAL_ADVERSARIAL, 91.88) # Recalculado: (100 - (0.15*10 + 9.85*8.1)) / 100 = 91.88%

# 4. Teste de Latência (Wake condicional vs. RTC) - Simulação conceitual
# Se o wake for por interrupção (condicional), a latência é baixa (T_wake_overhead).
# Se for por RTC periódico, a latência é o intervalo (T_intervalo).
print("\n--- Análise de Latência ---")
print("Wake Condicional (Interrupção): Latência ~ T_WAKE_OVERHEAD (0.05s) - Ideal para resposta rápida.")
print("Wake Periódico (RTC): Latência ~ T_INTERVALO (10s) - Adequado para monitoramento não urgente.")

# Verificação final do critério de sucesso (pelo caso feliz)
assert testar_cenario("Verificação Critério Sucesso", INTERVALO_FELIZ, C_SLEEP_IDEAL) >= 20.0
