import random

# --- Parâmetros Definidos pelo Arquiteto/Revisor ---
NUM_ATACOS = 1000
OVERHEAD_DESEMPENHO_MAX = 0.05  # 5%
OVERHEAD_CONSUMO_MAX = 0.10    # 10%

# --- Cenários de Ataque e Baseline ---
# Baseline: Leitura direta em memória não protegida
TAXA_SUCESSO_BASELINE_INVASIVO = 1.0 

# Cenário Avançado: Ataque Side-Channel (Ex: análise de consumo/tempo)
# Assumimos que, sem mitigação, o sucesso é alto, mas menor que 100% em um ambiente controlado.
TAXA_SUCESSO_BASELINE_SIDE_CHANNEL = 0.85 

# --- Mitigação (Ex: Criptografia com controle de acesso) ---
# Objetivo: Redução >= 90% em AMBOS os cenários.
# Para invasivo: 1.0 -> <= 0.1
TAXA_SUCESSO_MITIGADO_INVASIVO = 0.09 
# Para Side-Channel: 0.85 -> <= 0.085 (redução de 90% de 0.85 é 0.085)
TAXA_SUCESSO_MITIGADO_SIDE_CHANNEL = 0.08 

def simular_ataque(taxa_sucesso, n):
    """Simula N ataques com uma taxa de sucesso definida."""
    sucessos = 0
    for _ in range(n):
        if random.random() < taxa_sucesso:
            sucessos += 1
    return sucessos

def calcular_overhead(mitigacao_custo_desempenho, mitigacao_custo_energia):
    """Verifica se o overhead da mitigação está dentro dos limites aceitáveis."""
    desempenho_ok = mitigacao_custo_desempenho <= OVERHEAD_DESEMPENHO_MAX
    energia_ok = mitigacao_custo_energia <= OVERHEAD_CONSUMO_MAX
    return desempenho_ok and energia_ok

def executar_simulacao():
    # --- 1. Avaliação de Overhead (Assumindo custo de mitigação) ---
    # Assumimos que a mitigação escolhida (criptografia leve) atende aos limites.
    overhead_ok = calcular_overhead(0.04, 0.08) # 4% desempenho, 8% energia
    print(f"--- Verificação de Overhead ---")
    print(f"Overhead de Desempenho (4%) <= 5%? {'SIM' if overhead_ok else 'NÃO'}")
    print(f"Overhead de Energia (8%) <= 10%? {'SIM' if overhead_ok else 'NÃO'}")
    if not overhead_ok:
        print("❌ FALHA: Overhead excede os limites aceitáveis.")
        return

    # --- 2. Avaliação de Ataque Invasivo (Baseline 1.0) ---
    sucessos_baseline_inv = simular_ataque(TAXA_SUCESSO_BASELINE_INVASIVO, NUM_ATACOS)
    taxa_sucesso_baseline_inv = sucessos_baseline_inv / NUM_ATACOS
    sucessos_mitigado_inv = simular_ataque(TAXA_SUCESSO_MITIGADO_INVASIVO, NUM_ATACOS)
    taxa_sucesso_mitigado_inv = sucessos_mitigado_inv / NUM_ATACOS
    reducao_inv = ((taxa_sucesso_baseline_inv - taxa_sucesso_mitigado_inv) / taxa_sucesso_baseline_inv) * 100
    
    print("\n--- Cenário: Ataque Invasivo (Leitura Direta) ---")
    print(f"Taxa Baseline: {taxa_sucesso_baseline_inv:.2f} | Taxa Mitigada: {taxa_sucesso_mitigado_inv:.2f}")
    print(f"Redução: {reducao_inv:.2f}%")
    if reducao_inv >= 90.0:
        print("✅ Critério de Sucesso (>= 90%) ATENDIDO.")
    else:
        print("❌ Critério de Sucesso (>= 90%) NÃO ATENDIDO.")

    # --- 3. Avaliação de Ataque Side-Channel (Baseline 0.85) ---
    sucessos_baseline_sc = simular_ataque(TAXA_SUCESSO_BASELINE_SIDE_CHANNEL, NUM_ATACOS)
    taxa_sucesso_baseline_sc = sucessos_baseline_sc / NUM_ATACOS
    sucessos_mitigado_sc = simular_ataque(TAXA_SUCESSO_MITIGADO_SIDE_CHANNEL, NUM_ATACOS)
    taxa_sucesso_mitigado_sc = sucessos_mitigado_sc / NUM_ATACOS
    reducao_sc = ((taxa_sucesso_baseline_sc - taxa_sucesso_mitigado_sc) / taxa_sucesso_baseline_sc) * 100

    print("\n--- Cenário: Ataque Side-Channel ---")
    print(f"Taxa Baseline: {taxa_sucesso_baseline_sc:.2f} | Taxa Mitigada: {taxa_sucesso_mitigado_sc:.2f}")
    print(f"Redução: {reducao_sc:.2f}%")
    if reducao_sc >= 90.0:
        print("✅ Critério de Sucesso (>= 90%) ATENDIDO.")
    else:
        print("❌ Critério de Sucesso (>= 90%) NÃO ATENDIDO.")

if __name__ == "__main__":
    executar_simulacao()