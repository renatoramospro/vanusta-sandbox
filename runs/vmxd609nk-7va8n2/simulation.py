import random

# Parâmetros de simulação
NUM_ATACOS = 1000
TAXA_SUCESSO_BASELINE = 1.0  # 100% sucesso em memória não protegida
TAXA_SUCESSO_MITIGADO_ALVO = 0.1 # 10% sucesso (atingindo >90% de redução)

def simular_ataque(taxa_sucesso):
    """Simula N ataques com uma taxa de sucesso definida."""
    sucessos = 0
    for _ in range(NUM_ATACOS):
        if random.random() < taxa_sucesso:
            sucessos += 1
    return sucessos

def executar_simulacao():
    # 1. Baseline (Sem Mitigação)
    sucessos_baseline = simular_ataque(TAXA_SUCESSO_BASELINE)
    taxa_sucesso_baseline = sucessos_baseline / NUM_ATACOS

    # 2. Mitigação (Ex: Criptografia leve)
    sucessos_mitigado = simular_ataque(TAXA_SUCESSO_MITIGADO_ALVO)
    taxa_sucesso_mitigado = sucessos_mitigado / NUM_ATACOS

    # 3. Avaliação do Critério de Sucesso
    reducao_percentual = ((taxa_sucesso_baseline - taxa_sucesso_mitigado) / taxa_sucesso_baseline) * 100

    print(f"--- Simulação de Ataque em Memória Persistente (N={NUM_ATACOS}) ---")
    print(f"Taxa de Sucesso Baseline (Sem Proteção): {taxa_sucesso_baseline:.2f}")
    print(f"Taxa de Sucesso Mitigada: {taxa_sucesso_mitigado:.2f}")
    print(f"Redução Percentual na Taxa de Sucesso: {reducao_percentual:.2f}%")

    # Verificação do Critério de Sucesso
    if reducao_percentual >= 90.0:
        print("✅ Critério de Sucesso (Redução >= 90%) ATENDIDO na simulação.")
    else:
        print("❌ Critério de Sucesso (Redução >= 90%) NÃO ATENDIDO na simulação.")

if __name__ == "__main__":
    executar_simulacao()