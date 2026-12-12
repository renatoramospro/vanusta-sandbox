import random
import math
from collections import Counter

# --- Configurações do Benchmark ---
N_SAMPLES = 1000  # Número de acessos para estimar a vazão
N_RUNS = 10      # Número de execuções para validação estatística
SECRET_BIT_TRUE = 1 # Dado secreto (0 ou 1)
LATENCY_BASE = 10 # Latência base em unidades de tempo
LATENCY_NOISE = 5 # Latência injetada (Mitigação)

def simulate_access(secret_bit, latency_type):
    """Simula o tempo de acesso à memória."""
    if latency_type == "baseline":
        # Tempo depende do bit secreto (ex: 10 se 0, 15 se 1)
        return LATENCY_BASE + (secret_bit * 5)
    elif latency_type == "mitigated":
        # Tempo constante, independente do bit secreto
        return LATENCY_BASE + LATENCY_NOISE
    return 0

def estimate_mutual_information(data_secret, data_timing):
    """Estima a Informação Mútua I(S; T) usando entropia e probabilidades."""
    # Contagem de ocorrências
    count_st = Counter(zip(data_secret, data_timing))
    total = len(data_secret)
    
    # Probabilidades P(s, t)
    p_st = {k: v / total for k, v in count_st.items()}
    
    # Probabilidades marginal P(s) e P(t)
    p_s = Counter(data_secret)
    p_t = Counter(data_timing)
    
    # Cálculo da Informação Mútua: I(S; T) = sum(P(s, t) * log2(P(s, t) / (P(s) * P(t))))
    mi = 0
    for (s, t), p_st_val in p_st.items():
        p_s_val = p_s[s]
        p_t_val = p_t[t]
        
        # Evitar log(0)
        if p_st_val > 0 and p_s_val > 0 and p_t_val > 0:
            mi += p_st_val * math.log2(p_st_val / (p_s_val * p_t_val))
            
    return mi

def run_benchmark(latency_type):
    """Executa o benchmark para um tipo de latência e coleta dados."""
    secret_data = [SECRET_BIT_TRUE] * N_SAMPLES
    timing_data = []
    
    for _ in range(N_SAMPLES):
        timing_data.append(simulate_access(SECRET_BIT_TRUE, latency_type))
        
    # Estima a vazão de informação
    mi = estimate_mutual_information(secret_data, timing_data)
    return mi

# --- Execução e Validação ---
baseline_mis = []
mitigated_mis = []

for _ in range(N_RUNS):
    baseline_mis.append(run_benchmark("baseline"))
    mitigated_mis.append(run_benchmark("mitigated"))

# Média e Redução
avg_baseline_mi = sum(baseline_mis) / N_RUNS
avg_mitigated_mi = sum(mitigated_mis) / N_RUNS

# Redução Percentual
reduction_percent = ((avg_baseline_mi - avg_mitigated_mi) / avg_baseline_mi) * 100

# Variância (para validação estatística)
var_baseline = sum((x - avg_baseline_mi)**2 for x in baseline_mis) / (N_RUNS - 1)
var_mitigated = sum((x - avg_mitigated_mi)**2 for x in mitigated_mis) / (N_RUNS - 1)

# Saída Observável
print(f"--- Resultados do Benchmark ({N_RUNS} execuções) ---")
print(f"Média MI Baseline: {avg_baseline_mi:.4f} bits/acesso")
print(f"Média MI Mitigada: {avg_mitigated_mi:.4f} bits/acesso")
print(f"Redução Percentual na Vazão: {reduction_percent:.2f}%")
print(f"Variância Baseline: {var_baseline:.4f}")
print(f"Variância Mitigada: {var_mitigated:.4f}")

# Verificação do Critério de Sucesso (Redução >= 90% e Variância <= 5%)
success_reduction = reduction_percent >= 90.0
success_variance = (var_baseline / avg_baseline_mi) * 100 < 5.0 # Simplificação da verificação de variância relativa
print(f"\nCritério de Redução (>= 90%): {success_reduction}")
print(f"Critério de Variância (Relativa < 5%): {success_variance}")

if success_reduction and success_variance:
    print("\nSUCESSO: O framework atendeu aos critérios de redução e estabilidade estatística simulada.")
else:
    print("\nFALHA: Um ou mais critérios de sucesso não foram atendidos.")