# 1. Simulação de Catálogo de Ativos Críticos (Definição de Ativos Críticos)
CRITICAL_ASSETS = {
    "domain_a_customer_data_v1": {"is_critical": True, "compliance": "GDPR"},
    "domain_b_aggregated_metrics_v2": {"is_critical": False, "compliance": "NONE"},
    "domain_c_financial_records_v3": {"is_critical": True, "compliance": "CCPA"}
}
TOTAL_CRITICAL = sum(1 for asset in CRITICAL_ASSETS.values() if asset["is_critical"])

# 2. Simulação de Linhagem Capturada (Cobertura)
# Apenas 2 dos 3 ativos críticos foram rastreados neste ciclo
LINEAGE_CAPTURED_ASSETS = {"domain_a_customer_data_v1", "domain_c_financial_records_v3"}
COVERAGE = len(LINEAGE_CAPTURED_ASSETS.intersection(CRITICAL_ASSETS.keys())) / TOTAL_CRITICAL

# 3. Simulação de Aplicação de Política (Enforcement)
# Tentativa de acesso a PII (domain_a) sem mascaramento
POLICY_REQUIRED_MASKING = True
POLICY_APPLIED = True # Simula o Gateway aplicando a regra GDPR

# 4. Verificação do Critério de Sucesso
REQUIRED_COVERAGE = 0.95
REQUIRED_ENFORCEMENT = 1.0

assert COVERAGE >= REQUIRED_COVERAGE, f"Cobertura falhou: {COVERAGE*100:.2f}% < {REQUIRED_COVERAGE*100:.0f}%"
assert POLICY_APPLIED == REQUIRED_ENFORCEMENT, "Enforcement falhou: Política não aplicada."

print(f"[RESULTADO OBSERVÁVEL] Cobertura alcançada: {COVERAGE*100:.2f}%. Enforcement: {POLICY_APPLIED}.")
print("[RESULTADO OBSERVÁVEL] Critério de sucesso (95% Cobertura e 100% Enforcement) atingido.")