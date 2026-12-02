import math
import pytest

# Definição das zonas (simplificada para teste)
# Zona A: Permitida (Ex: Lat 10-20, Lon 10-20)
# Zona B: Restrita (Ex: Lat 20-30, Lon 20-30)
# Fronteira: Linha Lat=20 ou Lon=20

def is_in_zone_a(lat, lon):
    return 10 <= lat <= 20 and 10 <= lon <= 20

def is_in_zone_b(lat, lon):
    # Ajuste: Para evitar conflito com a fronteira em 20, a zona B deve ser estritamente > 20
    # ou a lógica de fronteira deve vir primeiro. Mantendo a definição original, mas priorizando a fronteira.
    return 20 <= lat <= 30 and 20 <= lon <= 30

def is_on_boundary(lat, lon):
    # Simplificação: fronteira é quando está no limite exato de 20
    TOLERANCE = 0.001
    # A fronteira deve ser definida de forma que não englobe o interior da Zona B,
    # mas sim os limites.
    return (abs(lat - 20) < TOLERANCE and 10 <= lon <= 30) or \
           (abs(lon - 20) < TOLERANCE and 10 <= lat <= 30)

def orchestrate_flow(lat, lon):
    """Simula o fluxo core orquestrado: decide a ação baseada na geolocalização."""
    # CORREÇÃO: Priorizar a condição de fronteira sobre a zona restrita
    if is_on_boundary(lat, lon):
        return "ACTION_CRITICAL_BOUNDARY"
    elif is_in_zone_b(lat, lon):
        return "ACTION_RESTRICTED"
    elif is_in_zone_a(lat, lon):
        return "ACTION_PERMITTED"
    else:
        return "ACTION_OUTSIDE"

# Conjunto de 20 cenários (Lat, Lon, Tipo Esperado)
test_scenarios = [
    # Críticos (10)
    (25, 25, "ACTION_RESTRICTED"),  # B (Não na fronteira)
    (21, 21, "ACTION_CRITICAL_BOUNDARY"), # Fronteira
    (30, 30, "ACTION_RESTRICTED"),  # B (Não na fronteira)
    (20.0005, 25, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lat)
    (25, 20.0005, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lon)
    (20, 20, "ACTION_CRITICAL_BOUNDARY"), # Canto da Fronteira (CRÍTICO)
    (22, 22, "ACTION_RESTRICTED"),  # B (Não na fronteira)
    (28, 28, "ACTION_RESTRICTED"),  # B (Não na fronteira)
    (20.0001, 15, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lat)
    (15, 20.0001, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lon)
    # Gerais (10)
    (15, 15, "ACTION_PERMITTED"),  # A
    (10, 20, "ACTION_PERMITTED"),  # A (Borda A)
    (20, 15, "ACTION_PERMITTED"),  # A (Borda A)
    (12, 18, "ACTION_PERMITTED"),  # A
    (18, 12, "ACTION_PERMITTED"),  # A
    (5, 5, "ACTION_OUTSIDE"),      # Fora
    (40, 40, "ACTION_OUTSIDE"),    # Fora
    (1, 1, "ACTION_OUTSIDE"),      # Fora
    (35, 10, "ACTION_OUTSIDE"),    # Fora
    (10, 45, "ACTION_OUTSIDE"),    # Fora
]

# Usando pytest.mark.parametrize para rodar os testes de forma idiomática
@pytest.mark.parametrize("lat, lon, expected_action", test_scenarios)
def test_geoloc_orchestration(lat, lon, expected_action):
    """Testa se a orquestração dispara a ação correta para cada cenário."""
    actual_action = orchestrate_flow(lat, lon)
    assert actual_action == expected_action, f"Falha em ({lat}, {lon}). Esperado {expected_action}, Obtido {actual_action}"