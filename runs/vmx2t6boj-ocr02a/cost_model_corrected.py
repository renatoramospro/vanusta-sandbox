# --- Parâmetros de Custo (Simulados) ---
COST_FIXED_MONTHLY = 100.00  # Custos base (DB, etc.)
COST_REQ_PER_UNIT = 0.0001  # Custo variável por requisição
COST_EGRESS_PER_GB = 0.09   # Custo oculto de rede
COST_LOG_API_PER_CALL = 0.00005 # Custo oculto de logs

# --- Dados do Cenário 1 (Multitenancy Assimétrico) ---
TENANTS_DATA = {
    "Tenant_A": {"requests": 800000, "egress_gb": 50, "log_calls": 10000},
    "Tenant_B": {"requests": 180000, "egress_gb": 10, "log_calls": 2000},
    "Tenant_C": {"requests": 20000, "egress_gb": 1, "log_calls": 500},
}

def calculate_tenant_cost(tenant_data, fixed_cost_share):
    """Calcula o custo total e o custo unitário por tenant."""
    # 1. Custos Variáveis por Comportamento
    var_cost = (tenant_data['requests'] * COST_REQ_PER_UNIT) + \
               (tenant_data['egress_gb'] * COST_EGRESS_PER_GB) + \
               (tenant_data['log_calls'] * COST_LOG_API_PER_CALL)
    
    # 2. Alocação do Custo Fixo (Proporcional ao uso de requisições)
    # Nota: Em FinOps real, a alocação de custo fixo é complexa (ex: por recurso), 
    # mas usamos proporção de requisições para este modelo paramétrico.
    fixed_cost_allocated = fixed_cost_share * (tenant_data['requests'] / TOTAL_REQUESTS_MONTHLY)
    
    total_cost = var_cost + fixed_cost_allocated
    
    # Custo unitário por 1000 requisições
    unit_cost_1k = (total_cost / tenant_data['requests']) * 1000
    
    return total_cost, unit_cost_1k

# --- Execução ---
TOTAL_REQUESTS_MONTHLY = sum(t['requests'] for t in TENANTS_DATA.values())
TOTAL_COST_VAR = sum(
    (t['requests'] * COST_REQ_PER_UNIT) + 
    (t['egress_gb'] * COST_EGRESS_PER_GB) + 
    (t['log_calls'] * COST_LOG_API_PER_CALL) 
    for t in TENANTS_DATA.values()
)
TOTAL_COST_MONTHLY = COST_FIXED_MONTHLY + TOTAL_COST_VAR

# Distribuição do custo fixo proporcionalmente às requisições
fixed_cost_share = COST_FIXED_MONTHLY 

print(f"--- Modelagem de Custo Unitário (Cenário 1: Multitenancy Assimétrico) ---")
print(f"Custo Total Mensal Estimado: ${TOTAL_COST_MONTHLY:.4f}")
print(f"Total de Requisições: {TOTAL_REQUESTS_MONTHLY:,}")
print("-" * 50)

for tenant, data in TENANTS_DATA.items():
    total_cost, unit_cost_1k = calculate_tenant_cost(data, fixed_cost_share)
    print(f"Tenant {tenant}:")
    print(f"  Custo Total: ${total_cost:.4f}")
    print(f"  Custo por 1k Req: ${unit_cost_1k:.4f}")

# Verificação de sucesso: O modelo agora suporta granularidade por tenant e custos comportamentais.
print("\nSucesso: O modelo agora incorpora custos variáveis (egress/logs) e permite cálculo unitário por tenant, corrigindo a simplificação anterior.")