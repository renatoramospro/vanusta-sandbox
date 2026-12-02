import math
import pytest

# Definição das zonas (simplificada para teste)
# Zona A: Permitida (10 < Lat < 20, 10 < Lon < 20) - Estritamente interna
# Zona B: Restrita (20 < Lat < 30, 20 < Lon < 30) - Estritamente interna
# Fronteira: Linha Lat=20 ou Lon=20 (incluindo os limites 10/30 se aplicável)

TOLERANCE = 0.001

def is_in_zone_a_strict(lat, lon):
    # Estritamente dentro da Zona A (excluindo limites 10 e 20)
    return 10 < lat < 20 and 10 < lon < 20

def is_in_zone_b_strict(lat, lon):
    # Estritamente dentro da Zona B (excluindo limites 20 e 30)
    return 20 < lat < 30 and 20 < lon < 30

def is_on_boundary(lat, lon):
    # Fronteira é quando está no limite exato de 20 (ou 10/30 se for a fronteira entre A e B)
    # Focando na fronteira crítica em Lat=20 ou Lon=20
    is_lat_boundary = abs(lat - 20) < TOLERANCE
    is_lon_boundary = abs(lon - 20) < TOLERANCE
    
    # Verifica se está no limite de 20, mas não estritamente dentro de A ou B
    return is_lat_boundary or is_lon_boundary

def orchestrate_flow(lat, lon):
    """Simula o fluxo core orquestrado: decide a ação baseada na geolocalização."""
    # Lógica de precedência corrigida:
    # 1. Fronteira (estado mais específico)
    if is_on_boundary(lat, lon):
        return "ACTION_CRITICAL_BOUNDARY"
    # 2. Zonas estritamente internas
    elif is_in_zone_a_strict(lat, lon):
        return "ACTION_PERMITTED"
    elif is_in_zone_b_strict(lat, lon):
        return "ACTION_RESTRICTED"
    # 3. Fora de todas as zonas definidas
    else:
        return "ACTION_OUTSIDE"

# Cenários ajustados para refletir a nova definição estrita de zonas e fronteira
test_scenarios = [
    # Críticos (Fronteira em 20)
    (21, 21, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (21, 21) -> CRÍTICO
    (20.0005, 25, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lat)
    (25, 20.0005, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lon)
    (20, 20, "ACTION_CRITICAL_BOUNDARY"), # Canto da Fronteira (CRÍTICO)
    (20.0001, 15, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lat)
    (15, 20.0001, "ACTION_CRITICAL_BOUNDARY"), # Fronteira (Lon)
    # Cenários de Zona B (Estritamente > 20)
    (25, 25, "ACTION_RESTRICTED"),
    (30, 30, "ACTION_OUTSIDE"), # Fora da Zona B estrita (30 é limite)
    (22, 22, "ACTION_RESTRICTED"),
    (28, 28, "ACTION_RESTRICTED"),
    # Cenários de Zona A (Estritamente < 20)
    (15, 15, "ACTION_PERMITTED"),
    (12, 18, "ACTION_PERMITTED"),
    (18, 12, "ACTION_PERMITTED"),
    (10.0001, 15, "ACTION_PERMITTED"), # Próximo ao limite 10
    (15, 10.0001, "ACTION_PERMITTED"), # Próximo ao limite 10
    # Gerais (Fora)
    (5, 5, "ACTION_OUTSIDE"),
    (40, 40, "ACTION_OUTSIDE"),
    (1, 1, "ACTION_OUTSIDE"),
    (35, 10, "ACTION_OUTSIDE"),
    (10, 45, "ACTION_OUTSIDE"),
]

@pytest.mark.parametrize("lat, lon, expected_action", test_scenarios)
def test_geoloc_orchestration(lat, lon, expected_action):
    """Testa se a orquestração dispara a ação correta para cada cenário."""
    actual_action = orchestrate_flow(lat, lon)
    assert actual_action == expected_action, f"Falha em ({lat}, {lon}). Esperado {expected_action}, Obtido {actual_action}"