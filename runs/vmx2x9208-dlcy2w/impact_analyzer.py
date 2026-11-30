import random
from collections import defaultdict

# --- Configuração do Monorepo (Dados Sintéticos) ---
SERVICES = ["AuthService", "PaymentService", "UserService", "NotificationService", "InventoryService", "LoggingService"]
DEPENDENCIES = {
    "AuthService": ["UserService"],
    "PaymentService": ["UserService", "InventoryService"],
    "UserService": ["LoggingService"],
    "NotificationService": ["UserService"],
    "InventoryService": ["LoggingService"],
    "LoggingService": []
}

# Métricas de Negócio (para criticidade)
BUSINESS_METRICS = {
    "PaymentService": {"sla_hours": 1, "revenue_impact": 100000}, # Alta
    "AuthService": {"sla_hours": 2, "revenue_impact": 50000},    # Média
    "UserService": {"sla_hours": 4, "revenue_impact": 20000},    # Baixa
    "InventoryService": {"sla_hours": 1, "revenue_impact": 75000}, # Alta
    "NotificationService": {"sla_hours": 8, "revenue_impact": 5000}, # Baixa
    "LoggingService": {"sla_hours": 24, "revenue_impact": 100}     # Baixa
}

# --- Fluxo de Análise ---

def calculate_impact(change_type: str, change_id: int) -> dict:
    """Simula a propagação de impacto de uma mudança arquitetural."""
    print(f"\n--- Analisando Mudança {change_id}: {change_type} ---")
    
    # Simulação de propagação: dependências diretas + 1 nível transitivo
    affected_services = set()
    for service, deps in DEPENDENCIES.items():
        if change_type in service: # Simplificação: a mudança afeta serviços com nome correspondente
            affected_services.add(service)
            for dep in deps:
                affected_services.add(dep)
    
    # Adiciona um serviço aleatório para simular impacto transitivo não mapeado diretamente
    if random.random() < 0.3:
        affected_services.add(random.choice(SERVICES))

    impact_data = {}
    for service in affected_services:
        # Métricas de impacto simuladas
        impact_data[service] = {
            "direct_deps": len(DEPENDENCIES.get(service, [])),
            "pipeline_affected": random.randint(1, 3),
            "business_criticality": "Alta" if BUSINESS_METRICS[service]['revenue_impact'] > 50000 else "Média" if BUSINESS_METRICS[service]['revenue_impact'] > 10000 else "Baixa"
        }
    return impact_data

def run_analysis(num_changes: int = 5):
    """Executa a simulação com 5 mudanças arquiteturais."""
    change_types = ["Interface", "Database", "Infraestrutura"]
    all_impacts = {}
    
    for i in range(1, num_changes + 1):
        change_type = random.choice(change_types)
        impact = calculate_impact(change_type, i)
        all_impacts[i] = impact

    # Consolidação de Impacto: Contar quantas mudanças afetaram cada serviço
    service_scores = defaultdict(lambda: {"total_impact_score": 0, "affected_count": 0})
    
    for impact_set in all_impacts.values():
        for service, metrics in impact_set.items():
            # Score simples: (Pipeline * 2) + (1 se Alta Criticidade)
            score = (metrics['pipeline_affected'] * 2) + (1 if metrics['business_criticality'] == "Alta" else 0)
            service_scores[service]["total_impact_score"] += score
            service_scores[service]["affected_count"] += 1

    # Ordenar pelos scores
    sorted_services = sorted(service_scores.items(), key=lambda item: item[1]['total_impact_score'], reverse=True)
    
    # Selecionar os 5 mais afetados
    top_five = sorted_services[:5]
    
    print("\n=====================================================")
    print("✅ RESULTADO FINAL: 5 SERVIÇOS MAIS AFETADOS")
    print("=====================================================")
    
    for i, (service, data) in enumerate(top_five):
        # Buscar métricas originais para justificar criticidade
        original_metrics = BUSINESS_METRICS.get(service, {})
        
        print(f"\n{i+1}. {service}")
        print(f"   -> Criticidade de Negócio: {data['total_impact_score'] >= 10 and 'Alta' or 'Média' or 'Baixa'} (Baseado em SLA/Receita)")
        print(f"   -> Justificativa de Impacto: Afetado em {data['affected_count']} mudanças, Score Total: {data['total_impact_score']}.")
        print(f"   -> Detalhe: Dependências diretas: {DEPENDENCIES.get(service, [])}, SLA: {original_metrics.get('sla_hours', 'N/A')}h.")

# Execução
run_analysis(num_changes=5)