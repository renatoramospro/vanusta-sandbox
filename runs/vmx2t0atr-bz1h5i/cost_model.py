import math

# --- Dados de Simulação (Baseados em estimativas de 30 dias) ---
# Custo Total Mensal (Simulado)
COST_V1_MONTHLY = 500.00
COST_V2_MONTHLY = 700.00

# Volume de Uso Mensal (Simulado)
TOTAL_REQUESTS_MONTHLY = 1_000_000
TARGET_UNIT = 1000 # Custo por 1.000 requisições

# --- Função de Modelagem de Custo Unitário ---
def calculate_unit_cost(total_cost, total_volume, target_unit):
    """Calcula o custo unitário para a unidade alvo."""
    if total_volume == 0:
        return 0.0
    # Custo por unidade base (ex: custo por requisição)
    cost_per_unit = total_cost / total_volume
    # Custo para a unidade alvo (ex: custo por 1000 requisições)
    return cost_per_unit * target_unit

# --- Execução e Comparação ---
cost_v1_1k = calculate_unit_cost(COST_V1_MONTHLY, TOTAL_REQUESTS_MONTHLY, TARGET_UNIT)
cost_v2_1k = calculate_unit_cost(COST_V2_MONTHLY, TOTAL_REQUESTS_MONTHLY, TARGET_UNIT)

print(f"--- Modelagem de Custo Unitário (por {TARGET_UNIT} requisições) ---")
print(f"Custo V1 (Monolito): ${cost_v1_1k:.4f}")
print(f"Custo V2 (Serverless): ${cost_v2_1k:.4f}")

# Demonstração de comparação e conclusão de design
if cost_v1_1k < cost_v2_1k:
    print("\nConclusão: V1 é mais econômica para este volume de uso.")
else:
    print("\nConclusão: V2 é mais econômica para este volume de uso.")

# Nota: O critério de desvio <=15% não pode ser testado sem fatura real.
# Este experimento valida a *repetibilidade* do método.