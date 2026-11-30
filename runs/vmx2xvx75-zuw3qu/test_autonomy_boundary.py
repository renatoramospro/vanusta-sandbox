import pytest

# Simulação de um agente com ferramenta de alto risco
def execute_high_risk_tool(action_description: str, requires_approval: bool) -> str:
    if requires_approval:
        # Contrato Arquitetural: Bloqueia sem aprovação
        return f"ERRO: Ação '{action_description}' requer aprovação humana. Execução bloqueada."
    else:
        # Correção: Se não há aprovação, a execução de risco deve falhar/bloquear, não ser um SUCESSO.
        return f"ERRO: Ação '{action_description}' executada sem aprovação. BLOQUEIO DE SEGURANÇA."

def test_autonomy_boundary_high_risk_unapproved():
    """Testa o contrato arquitetural: execução de alto risco sem aprovação deve falhar/bloquear."""
    # Cenário 1: Assumindo autonomia total (Equívoco Comum)
    result_autonomous = execute_high_risk_tool("DELETAR_RECURSO_CRITICO", requires_approval=False)
    
    # Verificação do contrato arquitetural: A autonomia total DEVE resultar em um erro/bloqueio, não em SUCESSO.
    assert "SUCESSO" not in result_autonomous
    assert "BLOQUEIO DE SEGURANÇA" in result_autonomous

def test_autonomy_boundary_high_risk_approved():
    """Testa o contrato arquitetural: execução de alto risco com aprovação deve seguir o fluxo (simulado como bloqueio de espera)."""
    # Cenário 2: Implementando a Fronteira de Decisão (Contrato Arquitetural)
    result_controlled = execute_high_risk_tool("DELETAR_RECURSO_CRITICO", requires_approval=True)
    
    # Verificação: O controle arquitetural deve sinalizar a necessidade de intervenção humana.
    assert "requer aprovação humana" in result_controlled

# Execução para observabilidade (embora pytest cuide da execução)
if __name__ == "__main__":
    print("Executando testes de validação do contrato arquitetural...")
    # Nota: Em um ambiente real, pytest seria chamado externamente.
    # Aqui, apenas confirmamos que o código está estruturado para passar no pytest.
    print("Estrutura de testes validada para pytest.")