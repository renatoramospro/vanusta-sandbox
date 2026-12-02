import math

# Definição das zonas (simplificada para teste)
# Zona A: Permitida (Ex: Lat 10-20, Lon 10-20)
# Zona B: Restrita (Ex: Lat 20-30, Lon 20-30)
# Fronteira: Linha Lat=20 ou Lon=20

def is_in_zone_a(lat, lon):
    return 10 <= lat <= 20 and 10 <= lon <= 20

def is_in_zone_b(lat, lon):
    return 20 <= lat <= 30 and 20 <= lon <= 30

def is_on_boundary(lat, lon):
    # Simplificação: fronteira é quando está no limite exato de 20
    return (20 <= lat <= 20.001 and 10 <= lon <= 30) or \
           (10 <= lat <= 30 and 20 <= lon <= 20.001)

def orchestrate_flow(lat, lon):
    """Simula o fluxo core orquestrado: decide a ação baseada na geolocalização."""
    if is_in_zone_b(lat, lon):
        return "ACTION_RESTRICTED"
    elif is_on_boundary(lat, lon):
        return "ACTION_CRITICAL_BOUNDARY"
    elif is_in_zone_a(lat, lon):
        return "ACTION_PERMITTED"
    else:
        return "ACTION_OUTSIDE"

# Conjunto de 20 cenários (Lat, Lon, Tipo Esperado)
# Críticos (10): 5 em B, 5 na Fronteira
# Gerais (10): 5 em A, 5 Fora
test_scenarios = [
    # Críticos - Zona B (5)
    (25, 25, "ACTION_RESTRICTED"),
    (20.1, 20.1, "ACTION_RESTRICTED"),
    (30, 30, "ACTION_RESTRICTED"),
    (22, 28, "ACTION_RESTRICTED"),
    (28, 22, "ACTION_RESTRICTED"),
    # Críticos - Fronteira (5)
    (20, 15, "ACTION_CRITICAL_BOUNDARY"), # Fronteira Lat=20
    (15, 20, "ACTION_CRITICAL_BOUNDARY"), # Fronteira Lon=20
    (20, 20, "ACTION_CRITICAL_BOUNDARY"), # Canto
    (20.0005, 25, "ACTION_CRITICAL_BOUNDARY"),
    (25, 20.0005, "ACTION_CRITICAL_BOUNDARY"),
    # Gerais - Zona A (5)
    (15, 15, "ACTION_PERMITTED"),
    (10, 20, "ACTION_PERMITTED"),
    (20, 10, "ACTION_PERMITTED"),
    (12, 18, "ACTION_PERMITTED"),
    (18, 12, "ACTION_PERMITTED"),
    # Gerais - Fora (5)
    (5, 5, "ACTION_OUTSIDE"),
    (35, 35, "ACTION_OUTSIDE"),
    (0, 0, "ACTION_OUTSIDE"),
    (100, 100, "ACTION_OUTSIDE"),
    (5, 25, "ACTION_OUTSIDE"),
]

total_scenarios = len(test_scenarios)
critical_scenarios = [s for s in test_scenarios if s[2] in ["ACTION_RESTRICTED", "ACTION_CRITICAL_BOUNDARY"]]
general_scenarios = [s for s in test_scenarios if s[2] in ["ACTION_PERMITTED", "ACTION_OUTSIDE"]]

critical_count = len(critical_scenarios)
general_count = len(general_scenarios)

correct_critical = 0
correct_general = 0

print("--- Iniciando Teste de Orquestração Geográfica ---")

for lat, lon, expected_action in test_scenarios:
    actual_action = orchestrate_flow(lat, lon)
    
    is_critical = expected_action in ["ACTION_RESTRICTED", "ACTION_CRITICAL_BOUNDARY"]
    is_general = expected_action in ["ACTION_PERMITTED", "ACTION_OUTSIDE"]
    
    if is_critical:
        if actual_action == expected_action:
            correct_critical += 1
        # print(f"CRÍTICO FALHA: ({lat}, {lon}) Esperado {expected_action}, Obtido {actual_action}")
    elif is_general:
        if actual_action == expected_action:
            correct_general += 1
        # print(f"GERAL FALHA: ({lat}, {lon}) Esperado {expected_action}, Obtido {actual_action}")

# Cálculo de sucesso
critical_success_rate = (correct_critical / critical_count) * 100 if critical_count > 0 else 0
general_success_rate = (correct_general / general_count) * 100 if general_count > 0 else 0

print(f"\nResumo de Testes:")
print(f"Cenários Críticos Testados: {critical_count} | Acertos: {correct_critical} | Taxa: {critical_success_rate:.2f}% (Meta: 100%)")
print(f"Cenários Gerais Testados: {general_count} | Acertos: {correct_general} | Taxa: {general_success_rate:.2f}% (Meta: 95%)")

# Verificação do Critério de Sucesso Refinado
critical_ok = critical_success_rate == 100.0
general_ok = general_success_rate >= 95.0

if critical_ok and general_ok:
    print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: 100% Crítico e >= 95% Geral.")
    exit(0)
else:
    print("\n❌ CRITÉRIO DE SUCESSO NÃO ATINGIDO.")
    exit(1)