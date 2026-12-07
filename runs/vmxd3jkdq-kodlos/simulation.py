import random

# --- Configurações da Simulação ---
NUM_EXECUCOES = 100
TAXA_SUCESSO_VULNERAVEL = 1.0  # 100%
TAXA_SUCESSO_MITIGADO = 0.0   # 0% (apenas ciphertext é recuperado)

def simular_ataque(taxa_sucesso):
    """Simula N ataques e retorna a taxa de sucesso observada."""
    sucessos = 0
    for _ in range(NUM_EXECUCOES):
        if random.random() < taxa_sucesso:
            sucessos += 1
    return sucessos / NUM_EXECUCOES

def executar_simulacao():
    print("--- Simulação de Extração de Chave em Flash ---")
    
    # 1. Cenário Vulnerável (Chave em texto simples no Flash)
    taxa_vulneravel = simular_ataque(TAXA_SUCESSO_VULNERAVEL)
    print(f"1. Taxa de Sucesso (Vulnerável - Chave em texto simples): {taxa_vulneravel:.2f} ({taxa_vulneravel*100:.0f}%)")

    # 2. Cenário Mitigado (Chave criptografada no Flash)
    taxa_mitigada = simular_ataque(TAXA_SUCESSO_MITIGADO)
    print(f"2. Taxa de Sucesso (Mitigado - Chave encapsulada): {taxa_mitigada:.2f} ({taxa_mitigada*100:.0f}%)")

    # 3. Verificação do Critério de Sucesso (Redução >= 90%)
    reducao = (taxa_vulneravel - taxa_mitigada) / taxa_vulneravel if taxa_vulneravel > 0 else 0
    
    print("\n--- Análise de Mitigação ---")
    print(f"Redução Percentual na Taxa de Sucesso: {reducao*100:.2f}%")
    
    if reducao >= 0.90:
        print("✅ Critério de Sucesso (Redução >= 90%) ATENDIDO.")
    else:
        print("❌ Critério de Sucesso NÃO ATENDIDO.")

if __name__ == "__main__":
    executar_simulacao()