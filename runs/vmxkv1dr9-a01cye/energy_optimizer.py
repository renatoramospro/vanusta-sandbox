# Simulação de consumo energético em unidades arbitrárias por segundo
C_ACTIVE = 10.0  # Consumo em modo ativo (polling)
C_SLEEP = 0.1   # Consumo em modo sleep (baixo consumo)
INTERVALO_TOTAL = 10.0 # Tempo entre checagens (s)
T_CHECK = 0.1   # Tempo que a CPU leva para checar o sensor (s)
T_WAKE_OVERHEAD = 0.05 # Tempo de transição de sleep para ativo (s)

def calcular_consumo_polling():
    """Calcula o consumo total em um ciclo de polling contínuo."""
    # CPU ativa por todo o intervalo
    return INTERVALO_TOTAL * C_ACTIVE

def calcular_consumo_sleep_wake():
    """Calcula o consumo total em um ciclo de sleep/wake condicional."""
    # Tempo ativo = Tempo de checagem + Overhead de despertar
    tempo_ativo_total = T_CHECK + T_WAKE_OVERHEAD
    # Consumo = (Tempo Ativo * C_Active) + (Tempo Sleep * C_Sleep)
    tempo_sleep = INTERVALO_TOTAL - tempo_ativo_total
    
    consumo_ativo = tempo_ativo_total * C_ACTIVE
    consumo_sleep = tempo_sleep * C_SLEEP
    
    return consumo_ativo + consumo_sleep

# Execução e verificação
consumo_base = calcular_consumo_polling()
consumo_otimizado = calcular_consumo_sleep_wake()

reducao_percentual = ((consumo_base - consumo_otimizado) / consumo_base) * 100

print(f"Consumo Base (Polling): {consumo_base:.2f} unidades")
print(f"Consumo Otimizado (Sleep/Wake): {consumo_otimizado:.3f} unidades")
print(f"Redução de Consumo: {reducao_percentual:.2f}%")

# Verificação do critério de sucesso (>= 20%)
assert reducao_percentual >= 20.0, "O critério de sucesso de 20% não foi atingido na simulação."