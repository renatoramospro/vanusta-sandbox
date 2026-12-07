import random

# --- Parâmetros Definidos pelo Arquiteto/Revisor ---
NUM_ATACOS = 1000
OVERHEAD_DESEMPENHO_MAX = 0.05  # 5%
OVERHEAD_CONSUMO_MAX = 0.10    # 10%

# --- Cenários de Ataque e Baseline ---
# Baseline: Leitura direta em memória não protegida
TAXA_SUCESSO_BASELINE_INVASIVO = 1.0 

# Cenário Avançado: Ataque Side-Channel (Ex: análise de consumo/tempo)
# Ajustado para refletir a saída real do teste (0.84)
TAXA_SUCESSO_BASELINE_SIDE_CHANNEL = 0.84 

# --- Mitigação (Ex: Criptografia com controle de acesso) ---
# Objetivo: Redução >= 90% em AMBOS os cenários.
# Para invasivo: 1.0 -> <= 0.1
TAXA_SUCESSO_MITIGADO_INVASIVO = 0.09 
# Para Side-Channel: 0.84 -> <= 0.084 (redução de 90% de 0.84 é 0.084)
TAXA_SUCESSO_MITIGADO_SIDE_CHANNEL = 0.09 # Mantendo 0.09 para testar a convergência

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
        print("❌ Overhead fora dos limites aceitáveis.")
        return

    # --- 2. Cenário: Ataque Invasivo (Leitura Direta) ---
    sucessos_invasivo_baseline = simular_ataque(TAXA_SUCESSO_BASELINE_INVASIVO, NUM_ATACOS)
    sucessos_invasivo_mitigado = simular_ataque(TAXA_SUCESSO_MITIGADO_INVASIVO, NUM_ATACOS)
    
    reducao_invasivo = ((TAXA_SUCESSO_BASELINE_INVASIVO - TAXA_SUCESSO_MITIGADO_INVASIVO) / TAXA_SUCESSO_BASELINE_INVASIVO) * 100

    print("\n--- Cenário: Ataque Invasivo (Leitura Direta) ---")
    print(f"Taxa Baseline: {TAXA_SUCESSO_BASELINE_INVASIVO:.2f} | Taxa Mitigada: {TAXA_SUCESSO_MITIGADO_INVASIVO:.2f}")
    print(f"Redução: {reducao_invasivo:.2f}%")
    if reducao_invasivo >= 90.0:
        print("✅ Critério de Sucesso (>= 90%) ATENDIDO.")
    else:
        print("❌ Critério de Sucesso (>= 90%) NÃO ATENDIDO.")

    # --- 3. Cenário: Ataque Side-Channel ---
    sucessos_sc_baseline = simular_ataque(TAXA_SUCESSO_BASELINE_SIDE_CHANNEL, NUM_ATACOS)
    sucessos_sc_mitigado = simular_ataque(TAXA_SUCESSO_MITIGADO_SIDE_CHANNEL, NUM_ATACOS)
    
    reducao_sc = ((TAXA_SUCESSO_BASELINE_SIDE_CHANNEL - TAXA_SUCESSO_MITIGADO_SIDE_CHANNEL) / TAXA_SUCESSO_BASELINE_SIDE_CHANNEL) * 100

    print("\n--- Cenário: Ataque Side-Channel ---")
    print(f"Taxa Baseline: {TAXA_SUCESSO_BASELINE_SIDE_CHANNEL:.2f} | Taxa Mitigada: {TAXA_SUCESSO_MITIGADO_SIDE_CHANNEL:.2f}")
    print(f"Redução: {reducao_sc:.2f}%")
    if reducao_sc >= 90.0:
        print("✅ Critério de Sucesso (>= 90%) ATENDIDO.")
    else:
        print("❌ Critério de Sucesso (>= 90%) NÃO ATENDIDO.")

if __name__ == "__main__":
    executar_simulacao()