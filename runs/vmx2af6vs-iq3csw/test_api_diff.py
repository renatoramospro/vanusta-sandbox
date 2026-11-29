import inspect
from typing import Callable, Any

# Simulação de um contrato de API (função Python)
def api_v1(user_id: int, name: str) -> dict:
    """Versão 1: user_id é int."""
    return {"id": user_id, "name": name}

# Simulação de uma versão alterada
def api_v2_breaking(user_id: str, name: str) -> dict:
    """Versão 2: user_id mudou de int para str (BREAKING)."""
    return {"id": user_id, "name": name}

def api_v2_compatible(user_id: int, optional_field: str = "default") -> dict:
    """Versão 2: Adição de campo opcional (COMPATÍVEL)."""
    return {"id": user_id, "name": "default_name", "optional": optional_field}

def analyze_signature(func: Callable) -> list:
    """Extrai assinaturas e tipos de parâmetros."""
    sig = inspect.signature(func)
    params = []
    for name, param in sig.parameters.items():
        # Simplificação: pega o tipo nativo ou 'Any' se não for claro
        param_type = str(param.annotation) if param.annotation != inspect.Parameter.empty else "Any"
        params.append((name, param_type))
    return params

def check_for_breaking_change(sig1: list, sig2: list) -> tuple[bool, list]:
    """Compara duas assinaturas para detectar mudanças incompatíveis."""
    breaking = False
    impact_details = []

    # 1. Verificação de remoção/adição de parâmetros (simplificado)
    names1 = {name for name, _ in sig1}
    names2 = {name for name, _ in sig2}

    if names1 - names2:
        breaking = True
        impact_details.append(f"Remoção de parâmetro(s): {names1 - names2}")
    if names2 - names1:
        breaking = True
        impact_details.append(f"Adição de parâmetro(s): {names2 - names1}")

    # 2. Verificação de mudança de tipo em parâmetros existentes
    common_names = names1.intersection(names2)
    for name in common_names:
        type1 = next(t for n, t in sig1 if n == name)
        type2 = next(t for n, t in sig2 if n == name)
        # Comparação de tipos (simplificada para strings de anotação)
        if type1 != type2 and type1 != "Any" and type2 != "Any":
            breaking = True
            impact_details.append(f"Mudança de tipo em '{name}': {type1} -> {type2}")

    return breaking, impact_details

# --- Testes ---

# Caso 1: Breaking Change (int -> str)
sig_v1_break = analyze_signature(api_v1)
sig_v2_break = analyze_signature(api_v2_breaking)
is_breaking_1, details_1 = check_for_breaking_change(sig_v1_break, sig_v2_break)

# Caso 2: Compatible Change (Adição de parâmetro opcional)
sig_v1_comp = analyze_signature(api_v1)
sig_v2_comp = analyze_signature(api_v2_compatible)
is_breaking_2, details_2 = check_for_breaking_change(sig_v1_comp, sig_v2_comp)

# Relatório de impacto (simulado)
print("--- Relatório de Impacto ---")
print(f"Caso 1 (V1 vs V2_Breaking): Breaking={is_breaking_1}")
if is_breaking_1:
    print(f"  Símbolo Afetado: api_v1/api_v2_breaking")
    print(f"  Tipo de Mudança: Incompatibilidade de Tipo")
    print(f"  Justificativa: {details_1[0]}")

print("-" * 30)
print(f"Caso 2 (V1 vs V2_Compatible): Breaking={is_breaking_2}")
if not is_breaking_2:
    print(f"  Símbolo Afetado: api_v1/api_v2_compatible")
    print(f"  Tipo de Mudança: Compatível (Adição Opcional)")
    print(f"  Justificativa: {details_2}")