# Definições de criticidade (simuladas)
CRITICALITY = {"payment_service": 5, "auth_service": 4, "logging_service": 1}
# Definições de exposição (simuladas: 1=interno, 5=externo)
EXPOSURE = {"payment_service": 5, "auth_service": 3, "logging_service": 1}

# Vulnerabilidades (Severity CVSS simulada)
VULNS = {
    "vuln_A": {"severity": 9.8, "service": "payment_service"}, # Alta severidade, Alto Risco
    "vuln_B": {"severity": 7.0, "service": "auth_service"},   # Média severidade, Médio Risco
    "vuln_C": {"severity": 9.0, "service": "logging_service"}  # Alta severidade, Baixo Risco (Equívoco Comum)
}

def calculate_risk_score(vuln_id):
    vuln = VULNS[vuln_id]
    service = vuln["service"]
    
    # Fórmula de Risco Ponderado: (Severity * Criticality) * Exposure
    # Isso garante que um serviço crítico e exposto amplifica o risco.
    risk = vuln["severity"] * CRITICALITY[service] * EXPOSURE[service]
    return risk

# Cálculo e ordenação
scored_vulns = {}
for vid in VULNS:
    score = calculate_risk_score(vid)
    scored_vulns[vid] = score

# Ordenar por score decrescente
sorted_vulns = sorted(scored_vulns.items(), key=lambda item: item[1], reverse=True)

print("--- Priorização de Vulnerabilidades ---")
for vid, score in sorted_vulns:
    print(f"Vulnerabilidade: {vid} | Score de Risco: {score:.2f} | Serviço: {VULNS[vid]['service']}")

# Verificação do contraexemplo: vuln_C (9.0 em logging_service) vs vuln_B (7.0 em auth_service)
# Score C: 9.0 * 1 * 1 = 9.0
# Score B: 7.0 * 4 * 3 = 84.0
# O experimento demonstra que vuln_B é priorizada muito acima de vuln_C, refutando o equívoco.