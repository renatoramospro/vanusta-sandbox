import inspect
from typing import Callable, Any

# --- Contratos Simulados ---
def api_v1(user_id: int, name: str, email: str) -> dict:
    """Versão 1: user_id, name, email são obrigatórios."""
    return {"id": user_id, "name": name, "email": email}

def api_v2_breaking_removal(user_id: int, name: str) -> dict:
    """Versão 2: email foi removido (BREAKING)."""
    return {"id": user_id, "name": name}

def api_v2_breaking_type_change(user_id: str, name: str) -> dict:
    """Versão 2: user_id mudou de int para str (BREAKING)."""
    return {"id": user_id, "name": name}

def api_v2_compatible(user_id: int, optional_field: str = "default") -> dict:
    """Versão 2: Adição de campo opcional (COMPATÍVEL)."""
    return {"id": user_id, "name": "default_name", "optional": optional_field}

# --- Lógica de Análise ---
def analyze_signature(func: Callable) -> list:
    """Extrai assinaturas e tipos de parâmetros (Nome, Tipo, Default)."""
    sig = inspect.signature(func)
    params = []
    for name, param in sig.parameters.items():
        # Captura o tipo ou 'Any' se não anotado
        param_type = str(param.annotation) if param.annotation != inspect.Parameter.empty else "Any"
        # Inclui se tem valor padrão para distinguir obrigatório/opcional
        has_default = param.default is not inspect.Parameter.empty
        params.append((name, param_type, has_default))
    return params

def check_for_breaking_change(sig1: list, sig2: list) -> tuple[bool, list]:
    """Compara duas assinaturas para detectar mudanças incompatíveis."""
    breaking = False
    impact_details = []
    
    names1 = {n for n, t, d in sig1}
    names2 = {n for n, t, d in sig2}
    common_names = names1.intersection(names2)
    
    # 1. Verificação de Mudança de Tipo em Parâmetros Comuns
    for name in common_names:
        # Encontra os detalhes de tipo e default para o nome comum
        type1, _, _ = next((t, d) for n, t, d in sig1 if n == name)
        type2, _, _ = next((t, d) for n, t, d in sig2 if n == name)
        
        # Condição de Breaking Change: Mudança de tipo em parâmetros existentes
        if type1 != type2 and type1 != "Any" and type2 != "Any":
            breaking = True
            impact_details.append(f"Mudança de tipo em '{name}': {type1} -> {type2}")

    # 2. Verificação de Remoção de Parâmetro Obrigatório (Ataque ao equívoco 1 do Tester)
    removed_params = names1 - names2
    for name in removed_params:
        # Se o parâmetro removido era obrigatório em v1 (não tinha default)
        _, _, has_default1 = next((t, d) for n, t, d in sig1 if n == name)
        if not has_default1:
            breaking = True
            impact_details.append(f"Remoção de parâmetro obrigatório: '{name}'")

    # 3. Verificação de Reordenação (Ataque ao equívoco 2 do Tester)
    # Compara a ordem das listas de assinaturas (apenas nomes)
    order1 = [n for n, t, d in sig1]
    order2 = [n for n, t, d in sig2]
    if order1 != order2:
        # Verifica se a diferença é apenas de ordem (mesmos parâmetros, ordem diferente)
        if set(order1) == set(order2):
            breaking = True
            impact_details.append("Reordenação de parâmetros detectada (Breaking).")
        # Se os conjuntos de nomes são diferentes, a diferença já é capturada pelos pontos 1 e 2.

    # 4. Verificação de Adição de Parâmetro (Compatível se for opcional)
    added_params = names2 - names1
    for name in added_params:
        # Se o parâmetro adicionado em v2 é opcional (tem default), é compatível.
        _, _, has_default2 = next((t, d) for n, t, d in sig2 if n == name)
        if not has_default2:
            # Adição de parâmetro obrigatório é BREAKING
            breaking = True
            impact_details.append(f"Adição de parâmetro obrigatório: '{name}'")
        # Se for opcional (has_default2 == True), é compatível, e não marcamos 'breaking=True'.

    return breaking, impact_details

def test_breaking_change_detection():
    """Testa a lógica geral de detecção de breaking changes."""
    # Teste 1: Remoção de parâmetro obrigatório
    sig_v1 = analyze_signature(api_v1)
    sig_v2_rem = analyze_signature(api_v2_breaking_removal)
    is_breaking, details = check_for_breaking_change(sig_v1, sig_v2_rem)
    assert is_breaking is True, "Falha: Deveria detectar breaking change (remoção)"
    assert any("Remoção de parâmetro obrigatório: 'email'" in d for d in details), "Falha: Detalhe de remoção ausente"
    print("Teste 1 (Breaking Change - Remoção) APROVADO.")

    # Teste 2: Mudança de tipo (int -> str)
    sig_v1 = analyze_signature(api_v1)
    sig_v2_type = analyze_signature(api_v2_breaking_type_change)
    is_breaking, details = check_for_breaking_change(sig_v1, sig_v2_type)
    assert is_breaking is True, "Falha: Deveria detectar breaking change (mudança de tipo)"
    assert any("Mudança de tipo em 'user_id': <class 'int'> -> <class 'str'>" in d for d in details), "Falha: Detalhe de mudança de tipo ausente"
    print("Teste 2 (Breaking Change - Tipo) APROVADO.")

    # Teste 3: Reordenação de parâmetros (Simulação)
    def api_v1_reorder(name: str, user_id: int, email: str) -> dict: pass
    sig_v1_reorder = analyze_signature(api_v1_reorder)
    sig_v1_original = analyze_signature(api_v1)
    is_breaking, details = check_for_breaking_change(sig_v1_original, sig_v1_reorder)
    assert is_breaking is True, "Falha: Deveria detectar breaking change (reordenação)"
    assert any("Reordenação de parâmetros detectada (Breaking)." in d for d in details), "Falha: Detalhe de reordenação ausente"
    print("Teste 3 (Breaking Change - Reordenação) APROVADO.")

    # Teste 4: Adição de parâmetro opcional (COMPATÍVEL) - CORREÇÃO DO FALHO
    sig_v1_comp = analyze_signature(api_v1)
    sig_v2_comp = analyze_signature(api_v2_compatible)
    is_breaking, details = check_for_breaking_change(sig_v1_comp, sig_v2_comp)
    assert is_breaking is False, "Falha: Não deveria detectar breaking change (adição opcional)"
    print("Teste 4 (Compatível - Adição Opcional) APROVADO.")

    # Teste 5: Adição de parâmetro obrigatório (BREAKING) - Novo cenário
    def api_v2_breaking_add_req(user_id: int, name: str, required_new: str) -> dict: pass
    sig_v1_base = analyze_signature(api_v1)
    sig_v2_add_req = analyze_signature(api_v2_breaking_add_req)
    is_breaking, details = check_for_breaking_change(sig_v1_base, sig_v2_add_req)
    assert is_breaking is True, "Falha: Deveria detectar breaking change (adição obrigatória)"
    assert any("Adição de parâmetro obrigatório: 'required_new'" in d for d in details), "Falha: Detalhe de adição obrigatória ausente"
    print("Teste 5 (Breaking Change - Adição Obrigatória) APROVADO.")


def test_compatible_change_detection():
    """Testa adição de parâmetro opcional (Compatível)."""
    sig_v1_comp = analyze_signature(api_v1)
    sig_v2_comp = analyze_signature(api_v2_compatible)
    is_breaking, details = check_for_breaking_change(sig_v1_comp, sig_v2_comp)
    assert is_breaking is False, "Falha: Não deveria detectar breaking change (adição opcional)"
    print("Teste 4 (Compatível - Adição Opcional) APROVADO.")


if __name__ == "__main__":
    # Executa os testes e garante saída 0
    try:
        # Executando os testes de forma sequencial para garantir cobertura
        test_breaking_change_detection()
        print("\nTodos os testes de detecção de breaking changes foram concluídos com sucesso.")
    except AssertionError as e:
        print(f"\nERRO DE TESTE: {e}")
        exit(1)
    except Exception as e:
        print(f"\nERRO INESPERADO: {e}")
        exit(1)
    exit(0)