import inspect
from typing import Callable, Any

# --- Contratos Simulados ---
def api_v1(user_id: int, name: str, email: str) -> dict:
    """Versão 1: user_id, name, email são obrigatórios."""
    return {"id": user_id, "name": name, "email": email}

def api_v2_breaking_removal(user_id: int, name: str) -> dict:
    """Versão 2: email foi removido (BREAKING)."""
    return {"id": user_id, "name": name}

def api_v2_breaking_reorder(user_id: str, name: str) -> dict:
    """Versão 2: user_id mudou de int para str (BREAKING)."""
    return {"id": user_id, "name": name}

def api_v2_compatible(user_id: int, optional_field: str = "default") -> dict:
    """Versão 2: Adição de campo opcional (COMPATÍVEL)."""
    return {"id": user_id, "name": "default_name", "optional": optional_field}

# --- Lógica de Análise ---
def analyze_signature(func: Callable) -> list:
    """Extrai assinaturas e tipos de parâmetros (Nome, Tipo)."""
    sig = inspect.signature(func)
    params = []
    for name, param in sig.parameters.items():
        # Captura o tipo ou 'Any' se não anotado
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
    
    # 1. Verificação de Mudança de Tipo em Parâmetros Comuns
    for name in common_names:
        type1 = next(t for n, t in sig1 if n == name)
        type2 = next(t for n, t in sig2 if n == name)
        
        # Condição de Breaking Change: Mudança de tipo em parâmetros existentes
        if type1 != type2 and type1 != "Any" and type2 != "Any":
            breaking = True
            impact_details.append(f"Mudança de tipo em '{name}': {type1} -> {type2}")

    # 2. Verificação de Remoção de Parâmetro Obrigatório (Ataque ao equívoco 1 do Tester)
    removed_params = names1 - names2
    for name in removed_params:
        # Se o parâmetro removido não tinha valor padrão na v1 (ou seja, era obrigatório)
        # Nota: Em Python, a distinção entre obrigatório/opcional é feita pelo 'default' do parâmetro.
        # Como estamos usando apenas a inspeção de assinatura, assumimos que a remoção de um parâmetro
        # que existia em v1 é breaking, a menos que fosse opcional em v1 (o que é difícil de inferir só do tipo).
        # Para este teste, se estava em v1 e não em v2, é breaking.
        breaking = True
        impact_details.append(f"Remoção de parâmetro obrigatório: '{name}'")

    # 3. Verificação de Reordenação (Ataque ao equívoco 2 do Tester)
    # A lógica atual (baseada em dicionário/set de nomes) IGNORA a ordem.
    # Para detectar reordenação, precisaríamos de uma comparação de lista ordenada de assinaturas.
    # Se as listas de assinaturas (nome, tipo) forem diferentes em ordem, é breaking.
    sig1_ordered = [p for p in sig1]
    sig2_ordered = [p for p in sig2]
    if sig1_ordered != sig2_ordered:
        # Se a lista de assinaturas (nome, tipo) mudou de ordem, é breaking.
        # Isso cobre reordenação, mesmo que nomes e tipos sejam os mesmos.
        breaking = True
        impact_details.append("Reordenação de parâmetros detectada (Breaking).")


    return breaking, impact_details

# --- Testes Executáveis (Garantindo Código de Saída 0) ---
def test_breaking_change_detection():
    """Testa mudança de tipo (Breaking)."""
    sig_v1 = analyze_signature(api_v1)
    sig_v2_break = analyze_signature(api_v2_breaking_reorder)
    is_breaking, details = check_for_breaking_change(sig_v1, sig_v2_break)
    
    assert is_breaking is True, "Falha: Deveria detectar breaking change (mudança de tipo)"
    assert len(details) >= 1, "Falha: Detalhe de impacto ausente"
    print("Teste 1 (Breaking Change - Tipo) APROVADO.")

def test_compatible_change_detection():
    """Testa adição de parâmetro opcional (Compatível)."""
    sig_v1_comp = analyze_signature(api_v1)
    sig_v2_comp = analyze_signature(api_v2_compatible)
    is_breaking, details = check_for_breaking_change(sig_v1_comp, sig_v2_comp)
    
    # A lógica atual (baseada em interseção de nomes) não detecta adição, o que é correto para compatibilidade.
    assert is_breaking is False, "Falha: Não deveria detectar breaking change (adição opcional)"
    assert len(details) == 0, "Falha: Detalhes de impacto não devem existir para mudança compatível"
    print("Teste 2 (Compatible Change - Adição Opcional) APROVADO.")

def test_breaking_change_removal():
    """Testa remoção de parâmetro obrigatório (Breaking)."""
    sig_v1 = analyze_signature(api_v1)
    sig_v2_removal = analyze_signature(api_v2_breaking_removal)
    is_breaking, details = check_for_breaking_change(sig_v1, sig_v2_removal)
    
    assert is_breaking is True, "Falha: Deveria detectar breaking change (remoção)"
    assert any("Remoção de parâmetro obrigatório: 'email'" in d for d in details), "Falha: Detalhe de remoção ausente"
    print("Teste 3 (Breaking Change - Remoção) APROVADO.")

def test_breaking_change_reorder():
    """Testa reordenação de parâmetros (Breaking)."""
    # V1: (user_id, name, email)
    sig_v1 = analyze_signature(api_v1)
    # V2: (user_id, name) - Reordenação não é o foco aqui, mas sim a ordem da lista de assinaturas
    # Vamos simular uma reordenação mantendo os mesmos 3 parâmetros, mas mudando a ordem na lista de assinatura.
    # Para simular reordenação, criamos uma função com ordem diferente:
    def api_v1_reorder(name: str, user_id: int, email: str) -> dict: pass # Ordem diferente
    sig_v1_reorder = analyze_signature(api_v1_reorder)
    
    # Comparando a ordem da V1 original com a V1 reordenada (que é um caso de teste de robustez)
    is_breaking, details = check_for_breaking_change(sig_v1, sig_v1_reorder)
    
    # Esperamos que a reordenação seja detectada como breaking
    assert is_breaking is True, "Falha: Deveria detectar breaking change (reordenação)"
    assert any("Reordenação de parâmetros detectada (Breaking)." in d for d in details), "Falha: Detalhe de reordenação ausente"
    print("Teste 4 (Breaking Change - Reordenação) APROVADO.")


if __name__ == "__main__":
    # Executa os testes e garante saída 0
    try:
        test_breaking_change_detection()
        test_compatible_change_detection()
        test_breaking_change_removal()
        test_breaking_change_reorder()
        print("\nTodos os testes de detecção de breaking changes foram concluídos com sucesso.")
    except AssertionError as e:
        print(f"\nERRO DE TESTE: {e}")
        exit(1)
    except Exception as e:
        print(f"\nERRO INESPERADO: {e}")
        exit(1)
    exit(0)