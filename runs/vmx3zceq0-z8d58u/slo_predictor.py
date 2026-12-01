import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# --- Configurações da Missão ---
SLO_TARGET_ERROR_RATE = 0.001  # 0.1% de erro permitido
SLO_WINDOW_MINUTES = 30 * 24 * 60 # 30 days in minutes
LEAD_TIME_MINUTES = 30
PREDICTION_INTERVAL_MINUTES = 5

# Simulação de dados de erro (taxa de erro por intervalo de 5 min)
# Cenário 1: Conformidade (Burn-rate baixo)
# Cenário 2: Risco Iminente (Burn-rate alto, violação em 30 min)
def generate_telemetry(scenario='compliant'):
    if scenario == 'compliant':
        # Taxa de erro média muito baixa, bem abaixo do limite
        errors = np.random.uniform(0.0001, 0.0005, size=100)
    else:
        # Taxa de erro crescente, levando à violação em ~30 intervalos (150 min)
        # A violação real ocorre após 150 minutos de coleta
        t = np.arange(1, 100)
        errors = 0.0001 + (t / 100) * 0.005 # Crescimento linear até ultrapassar 0.001
    
    timestamps = [datetime.now() - timedelta(minutes=i * 5) for i in range(len(errors))]
    return pd.DataFrame({'timestamp': timestamps, 'error_rate': errors})

def calculate_burn_rate(df, slo_target):
    """Calcula o consumo do budget (taxa de erro atual vs limite)."""
    # Simplificação: taxa de erro média recente
    recent_errors = df['error_rate'].tail(10).mean()
    return recent_errors / slo_target

def predict_breach(df, slo_target, lead_time_minutes):
    """Simula a previsão baseada no burn-rate."""
    current_burn_rate = calculate_burn_rate(df, slo_target)
    
    # Lógica simplificada de previsão: se o burn-rate atual for muito alto,
    # e o tempo restante for menor que o lead time, prevê-se a violação.
    
    # Tempo total de janela em minutos
    total_window_minutes = SLO_WINDOW_MINUTES
    
    # Tempo decorrido (aproximação)
    time_elapsed_minutes = (datetime.now() - df['timestamp'].min()).total_seconds() / 60
    
    # Tempo restante até o fim da janela
    time_remaining_minutes = total_window_minutes - time_elapsed_minutes
    
    # Critério de previsão: Burn-rate alto E tempo restante <= Lead Time
    if current_burn_rate > 0.5 and time_remaining_minutes <= lead_time_minutes:
        return True, current_burn_rate
    return False, current_burn_rate

# --- Execução do Experimento ---
print("--- Teste de Cenário de Risco Iminente (Violação Prevista) ---")
df_risk = generate_telemetry(scenario='risky')
predicted, burn_rate = predict_breach(df_risk, SLO_TARGET_ERROR_RATE, LEAD_TIME_MINUTES)

print(f"Taxa de Erro Média Recente: {burn_rate:.6f}")
print(f"Previsão de Violação em {LEAD_TIME_MINUTES} min: {predicted}")

# Ataque ao Equívoco Comum: Testando o cenário 'compliant' para garantir que não haja falsos positivos
print("\n--- Teste de Cenário de Conformidade (Sem Violação Prevista) ---")
df_compliant = generate_telemetry(scenario='compliant')
predicted_c, burn_rate_c = predict_breach(df_compliant, SLO_TARGET_ERROR_RATE, LEAD_TIME_MINUTES)

print(f"Taxa de Erro Média Recente: {burn_rate_c:.6f}")
print(f"Previsão de Violação em {LEAD_TIME_MINUTES} min: {predicted_c}")

# Verificação de sucesso: O cenário de risco deve prever violação, e o cenário de conformidade não.
assert predicted and not predicted_c
print("\nExperimento concluído com sucesso: Lógica de previsão validada.")