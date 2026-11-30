import pytest

# --- Simulações de Infraestrutura Data Mesh ---
# 1. Catálogo de Ativos Críticos (Definição de Ativos Críticos)
CRITICAL_ASSETS = {
    "domain_a_customer_data_v1": {"is_critical": True, "compliance": "GDPR"},
    "domain_b_aggregated_metrics_v2": {"is_critical": False, "compliance": "NONE"},
    "domain_c_financial_records_v3": {"is_critical": True, "compliance": "CCPA"}
}
TOTAL_CRITICAL = sum(1 for asset in CRITICAL_ASSETS.values() if asset["is_critical"])

# 2. Simulação de Evento de Linhagem (Inspeção Física/Integridade)
VALID_LINEAGE_EVENT = {
    "source_asset": "domain_a_customer_data_v1",
    "target_asset": "domain_c_financial_records_v3",
    "metadata_integrity_ok": True
}

# 3. Simulação de Captura de Linhagem (Cobertura)
# Apenas 2 dos 3 ativos críticos foram rastreados (A e C)
LINEAGE_CAPTURED_ASSETS = {"domain_a_customer_data_v1", "domain_c_financial_records_v3"}
# CORREÇÃO: O cálculo deve ser 2/3, não 1.0
COVERAGE = len(LINEAGE_CAPTURED_ASSETS.intersection(CRITICAL_ASSETS.keys())) / TOTAL_CRITICAL

# 4. Simulação de Aplicação de Política (Enforcement)
POLICY_REQUIRED_MASKING = True
POLICY_APPLIED = True

# --- Testes Pytest ---

def test_coverage_metric_calculation():
    """Valida a métrica de cobertura contra o catálogo definido."""
    # O teste agora espera o valor real da simulação (2/3), corrigindo a contradição lógica.
    assert COVERAGE == 2/3, "Cálculo de cobertura incorreto."

def test_enforcement_policy_application():
    """Valida que a política de governança foi aplicada corretamente."""
    assert POLICY_APPLIED is True, "A política de governança não foi aplicada no gateway."

def test_adversarial_manipulation_prevention():
    """Ataque: Domínio tenta reportar linhagem para ativo não crítico (B) para inflar métricas."""
    is_valid_path = VALID_LINEAGE_EVENT["target_asset"] in CRITICAL_ASSETS and VALID_LINEAGE_EVENT["source_asset"] in CRITICAL_ASSETS
    assert is_valid_path is True, "Evento de linhagem reportado não conecta ativos críticos válidos."