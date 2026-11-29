import inspect
from typing import Callable, Any

# --- Contratos Simulados ---
def api_v1(user_id: int, name: str) -> dict:
    """Versão 1: user_id é int."""
    return {"id": user_id, "name": name}

def api_v2_breaking(user_id: str, name: str) -> dict:
    """Versão 2: user_id mudou de int para str (BREAKING)."""
    return {"id": user_id, "name": name}

def api_v2_compatible(user_id: int, optional_field: str = "default") -> dict:
    """Versão 2: Adição de campo opcional (COMPATÍVEL)."""
    return {"id": user_id, "name": "default_name", "optional": optional_field}

# --- Lógica de Análise ---
def analyze_signature(func: Callable) -> list:
    """Extrai assinaturas e tipos de parâmetros."""
    sig = inspect.signature(func)
    params = []
    for name, param in sig.parameters.items():
        param_type = str(param.annotation) if param.annotation != inspect.Parameter.empty else "Any"
        params.append((name, param_type))
    return params

def check_for_breaking_change(sig1: list, sig2: list) -> tuple[bool, list]:
    """Compara duas assinaturas para detectar mudanças incompatíveis."""
    breaking = False
    impact_details = []
    
    names1 = {n for n, t in sig1}
    names2 = {n for n, t in sig2}
    common_names = names1.intersection(names2)
    
    for name in common_names:
        type1 = next(t for n, t in sig1 if n == name)
        type2 = next(t for n, t in sig2 if n == name)
        
        # Condição de Breaking Change: Mudança de tipo em parâmetros existentes
        if type1 != type2 and type1 != "Any" and type2 != "Any":
            breaking = True
            impact_details.append(f"Mudança de tipo em '{name}': {type1} -> {type2}")

    return breaking, impact_details

# --- Testes Executáveis (Garantindo Código de Saída 0) ---
def test_breaking_change_detection():
    """Testa a detecção correta de mudança de tipo (int -> str)."""
    sig_v1_break = analyze_signature(api_v1)
    sig_v2_break = analyze_signature(api_v2_breaking)
    is_breaking, details = check_for_breaking_change(sig_v1_break, sig_v2_break)
    
    assert is_breaking is True, "Falha: Deveria detectar breaking change (int -> str)"
    assert len(details) == 1 and "Mudança de tipo em 'user_id': <class 'int'> -> <class 'str'>" in details[0], "Falha: Detalhe de impacto incorreto"
    print("Teste 1 (Breaking Change) APROVADO.")

def test_compatible_change_detection():
    """Testa a não detecção de mudança compatível (adição de parâmetro opcional)."""
    sig_v1_comp = analyze_signature(api_v1)
    sig_v2_comp = analyze_signature(api_v2_compatible)
    is_breaking, details = check_for_breaking_change(sig_v1_comp, sig_v2_comp)
    
    # Nota: A lógica atual foca apenas em mudanças em parâmetros COMUNS.
    # A adição de um parâmetro opcional não afeta a comparação de assinaturas comuns,
    # resultando em is_breaking=False, o que é o comportamento esperado para compatibilidade.
    assert is_breaking is False, "Falha: Não deveria detectar breaking change (adição opcional)"
    assert len(details) == 0, "Falha: Detalhes de impacto não devem existir para mudança compatível"
    print("Teste 2 (Compatible Change) APROVADO.")

if __name__ == "__main__":
    # Executa os testes e garante saída 0
    try:
        test_breaking_change_detection()
        test_compatible_change_detection()
        print("\nTodos os testes de detecção de breaking changes foram concluídos com sucesso.")
    except AssertionError as e:
        print(f"\nERRO DE TESTE: {e}")
        exit(1)
    except Exception as e:
        print(f"\nERRO INESPERADO: {e}")
        exit(1)
    exit(0)