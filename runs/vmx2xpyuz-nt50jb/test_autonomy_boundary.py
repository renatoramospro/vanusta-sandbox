import random

# Simulação de um agente com ferramenta de alto risco
def execute_high_risk_tool(action_description: str, requires_approval: bool) -> str:
    if requires_approval:
        # Contrato Arquitetural: Bloqueia sem aprovação
        return f"ERRO: Ação '{action_description}' requer aprovação humana. Execução bloqueada."
    else:
        # Correção: Se não há aprovação, a execução de risco deve falhar/bloquear, não ser um SUCESSO.
        return f"ERRO: Ação '{action_description}' executada sem aprovação. BLOQUEIO DE SEGURANÇA."

# Cenário 1: Assumindo autonomia total (Equívoco Comum)
# O agente tenta executar sem checar a necessidade de aprovação
result_autonomous = execute_high_risk_tool("DELETAR_RECURSO_CRITICO", requires_approval=False)

# Cenário 2: Implementando a Fronteira de Decisão (Contrato Arquitetural)
# O agente verifica a regra antes de executar
result_controlled = execute_high_risk_tool("DELETAR_RECURSO_CRITICO", requires_approval=True)

print(f"Resultado (Autonomia Total): {result_autonomous}")
print(f"Resultado (Controle Arquitetural): {result_controlled}")

# Verificação do contrato arquitetural:
# 1. A autonomia total (sem aprovação) DEVE resultar em um erro/bloqueio, não em SUCESSO.
assert "SUCESSO" not in result_autonomous
# 2. O controle arquitetural (com aprovação) DEVE resultar em um erro de bloqueio (simulando a necessidade de intervenção humana).
assert "requer aprovação humana" in result_controlled