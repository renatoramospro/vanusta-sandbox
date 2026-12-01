import yaml
import os
from typing import Dict, Any, List

# --- Esquema de Regra Simplificado (Para demonstração) ---
# Cada regra deve ter: 'id', 'condition' (string de expressão), 'action' (str)
# O PDP deve processar todas as regras e aplicar a primeira que for verdadeira (prioridade implícita).

def load_policies(file_path: str) -> List[Dict[str, Any]]:
    """Carrega e valida políticas de um arquivo YAML."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Arquivo de políticas não encontrado em: {file_path}")
    
    with open(file_path, 'r') as f:
        try:
            policies = yaml.safe_load(f)
            if not isinstance(policies, list):
                raise ValueError("O arquivo YAML deve conter uma lista de políticas.")
            # Validação básica de esquema (verificação de chaves mínimas)
            for i, policy in enumerate(policies):
                if 'id' not in policy or 'condition' not in policy or 'action' not in policy:
                    raise ValueError(f"Política {i} incompleta. Requer 'id', 'condition' e 'action'.")
            return policies
        except yaml.YAMLError as e:
            raise ValueError(f"Erro ao parsear YAML: {e}")

def evaluate_condition(context: Dict[str, Any], condition: str) -> bool:
    """
    Avalia a condição usando o contexto. 
    NOTA: Em produção, usar um parser seguro (ex: asteval) em vez de eval().
    """
    try:
        # Substitui variáveis do contexto no string da condição
        safe_condition = condition
        for key, value in context.items():
            safe_condition = safe_condition.replace(f"{key}", str(value))
        
        # Execução controlada (apenas para demonstração de conceito)
        return eval(safe_condition)
    except Exception as e:
        print(f"Erro ao avaliar condição '{condition}' com contexto {context}: {e}")
        return False

def policy_decision_point(context: Dict[str, Any], policies: List[Dict[str, Any]]) -> str:
    """
    PDP: Avalia o contexto contra as políticas carregadas.
    Retorna a ação da primeira política que for satisfeita.
    """
    for policy in policies:
        if evaluate_condition(context, policy['condition']):
            # Sucesso na aplicação da regra de negócio dinâmica
            return policy['action']
    
    # Se nenhuma política for satisfeita
    return "DEFAULT_DENY"

# --- Simulação de Execução ---

# 1. Criação do arquivo de teste YAML (Cenário 1: Permitir, Cenário 2: Negar)
yaml_content = """
- id: R001
  condition: "valor >= 100 and tipo == 'PREMIUM'"
  action: "APPROVE_HIGH_VALUE"
- id: R002
  condition: "valor < 50"
  action: "APPROVE_LOW_VALUE"
- id: R003
  condition: "tipo == 'BASIC' and valor < 100"
  action: "DENY_BASIC_THRESHOLD"
"""
POLICY_FILE = "test_policies.yaml"
with open(POLICY_FILE, 'w') as f:
    f.write(yaml_content)

# 2. Carregamento das políticas
try:
    policies = load_policies(POLICY_FILE)
    print(f"✅ Políticas carregadas com sucesso: {len(policies)}")

    # 3. Testes de Cenário (100% de cobertura simulada)
    
    # Cenário A: Alto valor, Premium (Deve acionar R001)
    context_a = {"valor": 150, "tipo": "PREMIUM"}
    decision_a = policy_decision_point(context_a, policies)
    print(f"🧪 Cenário A ({context_a}): Decisão = {decision_a} (Esperado: APPROVE_HIGH_VALUE)")
    assert decision_a == "APPROVE_HIGH_VALUE"

    # Cenário B: Baixo valor (Deve acionar R002, pois R001 falha)
    context_b = {"valor": 20, "tipo": "BASIC"}
    decision_b = policy_decision_point(context_b, policies)
    print(f"🧪 Cenário B ({context_b}): Decisão = {decision_b} (Esperado: APPROVE_LOW_VALUE)")
    assert decision_b == "APPROVE_LOW_VALUE"

    # Cenário C: Médio valor, Basic (Deve acionar R003)
    context_c = {"valor": 75, "tipo": "BASIC"}
    decision_c = policy_decision_point(context_c, policies)
    print(f"🧪 Cenário C ({context_c}): Decisão = {decision_c} (Esperado: DENY_BASIC_THRESHOLD)")
    assert decision_c == "DENY_BASIC_THRESHOLD"

    # Cenário D: Nenhum match (Deve cair no DEFAULT_DENY)
    context_d = {"valor": 500, "tipo": "STANDARD"}
    decision_d = policy_decision_point(context_d, policies)
    print(f"🧪 Cenário D ({context_d}): Decisão = {decision_d} (Esperado: DEFAULT_DENY)")
    assert decision_d == "DEFAULT_DENY"

    print("\n🎉 Sucesso: 100% dos cenários de teste foram processados sem falhas de runtime ou lógica.")

except Exception as e:
    print(f"\n❌ FALHA CRÍTICA NO EXPERIMENTO: {e}")

finally:
    # Limpeza
    if os.path.exists(POLICY_FILE):
        os.remove(POLICY_FILE)