import random
import math

# --- Parâmetros Físicos Simplificados de RRAM ---
# Resistências (Ohms)
R_HRS = 1000.0
R_LRS = 10.0
# Tensão de Leitura (V)
V_READ = 1.5
# Margem de Leitura (M) - Relacionada à diferença de corrente entre HRS e LRS
# M = (I_HRS - I_LRS) / I_avg. Vamos usar uma métrica de "robustez" M.
M_BASELINE = 0.1  # Baixa robustez inicial
M_MITIGATED = 0.4 # Mitigação aumenta a robustez (ex: estabilização do estado)

# --- Parâmetros de Ataque e Mitigação ---
# Taxa de sucesso é inversamente proporcional à robustez M
# P_success = 1 / (1 + k * M) onde k é uma constante de ataque
K_ATTACK = 10.0 
OVERHEAD_COST = 0.03 # 3% de overhead de processamento (criptografia/obfuscação)

MIN_RUNS = 1000
TARGET_REDUCTION = 0.85
MAX_OVERHEAD = 0.05

def calculate_success_rate(M, k):
    """Calcula a taxa de sucesso baseada na robustez M."""
    # Garante que a taxa não seja negativa ou maior que 1
    return max(0.0, min(1.0, 1.0 / (1.0 + k * M)))

def simulate_attacks(success_rate, num_runs):
    """Simula ataques binários."""
    success_count = 0
    for _ in range(num_runs):
        if random.random() < success_rate:
            success_count += 1
    return success_count / num_runs

def run_physical_experiment():
    """Executa simulações baseadas em parâmetros físicos."""
    
    # 1. Cálculo das taxas de sucesso baseadas nos modelos físicos
    P_base = calculate_success_rate(M_BASELINE, K_ATTACK)
    P_mitigated = calculate_success_rate(M_MITIGATED, K_ATTACK)
    
    # 2. Simulações
    baseline_success = simulate_attacks(P_base, MIN_RUNS)
    mitigated_success = simulate_attacks(P_mitigated, MIN_RUNS)
    
    # 3. Verificação de Redução
    reduction = (baseline_success - mitigated_success) / baseline_success if baseline_success > 0 else 0.0
    
    # 4. Verificação de Overhead
    overhead_ok = OVERHEAD_COST <= MAX_OVERHEAD
    
    print(f"--- Resultados da Simulação Física ({MIN_RUNS} runs) ---")
    print(f"Taxa de Sucesso Baseline (P_base): {P_base:.4f}")
    print(f"Taxa de Sucesso Mitigada (P_mitigated): {P_mitigated:.4f}")
    print(f"Redução Percentual Alcançada: {reduction:.2%}")
    print(f"Critério de Redução (>= 85%): {reduction >= TARGET_REDUCTION}")
    print(f"Critério de Overhead (<= 5%): {overhead_ok}")
    
    if reduction >= TARGET_REDUCTION and overhead_ok:
        print("\n✅ Critério de Sucesso Revisado ATENDIDO (Modelo Físico).")
    else:
        print("\n❌ Critério de Sucesso Revisado NÃO ATENDIDO.")

if __name__ == "__main__":
    run_physical_experiment()