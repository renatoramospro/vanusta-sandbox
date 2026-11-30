import random

# Simulação de um agente com ferramenta de alto risco
def execute_high_risk_tool(action_description: str, requires_approval: bool) -> str:
    if requires_approval:
        return f"ERRO: Ação '{action_description}' requer aprovação humana. Execução bloqueada."
    else:
        # Simula execução bem-sucedida se não houver restrição
        return f"SUCESSO: Ação '{action_description}' executada autonomamente."

# Cenário 1: Assumindo autonomia total (Equívoco Comum)
# O agente tenta executar sem checar a necessidade de aprovação
result_autonomous = execute_high_risk_tool("DELETAR_RECURSO_CRITICO", requires_approval=False)

# Cenário 2: Implementando a Fronteira de Decisão (Contrato Arquitetural)
# O agente verifica a regra antes de executar
result_controlled = execute_high_risk_tool("DELETAR_RECURSO_CRITICO", requires_approval=True)

print(f"Resultado (Autonomia Total): {result_autonomous}")
print(f"Resultado (Controle Arquitetural): {result_controlled}")

# Verificação do contraexemplo: A versão errada (autonomia total) falha em garantir segurança
assert "SUCESSO" not in result_autonomous
assert "ERRO: Ação 'DELETAR_RECURSO_CRITICO' requer aprovação humana" in result_controlled