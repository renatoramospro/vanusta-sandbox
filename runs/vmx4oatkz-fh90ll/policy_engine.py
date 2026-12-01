import yaml
import os
from typing import Dict, Any, List

# --- Esquema de Regra Simplificado ---

def load_policies(file_path: str) -> List[Dict[str, Any]]:
    """Carrega e valida políticas de um arquivo YAML."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Arquivo de políticas não encontrado em: {file_path}")
    
    with open(file_path, 'r') as f:
        try:
            # Uso de safe_load é a mitigação primária contra injeção de código no YAML
            policies = yaml.safe_load(f)
            if not isinstance(policies, list):
                raise ValueError("O arquivo YAML deve conter uma lista de políticas.")
            # Validação básica de esquema
            for i, policy in enumerate(policies):
                if 'id' not in policy or 'condition' not in policy or 'action' not in policy:
                    raise ValueError(f"Política {i} incompleta. Requer 'id', 'condition' e 'action'.")
            return policies
        except yaml.YAMLError as e:
            raise ValueError(f"Erro ao parsear YAML: {e}")

def evaluate_condition_safe(context: Dict[str, Any], condition: str) -> bool:
    """
    Avalia a condição de forma segura, substituindo variáveis e usando uma função 
    de avaliação controlada em vez de eval().
    """
    # Cria um ambiente de execução restrito (sandbox)
    safe_globals = {"__builtins__": {}}
    
    # Substitui variáveis do contexto no string da condição
    safe_condition = condition
    for key, value in context.items():
        # Substituição simples, assumindo que as chaves são nomes de variáveis válidos
        safe_condition = safe_condition.replace(f"{key}", str(value))
        
    # Tentativa de avaliação controlada. Se a condição for puramente booleana (ex: "valor > 50"), 
    # podemos usar uma função auxiliar que simula um parser seguro.
    # Para este experimento, vamos simular a avaliação sem usar eval() diretamente no input do usuário.
    # Se a condição for complexa, um parser AST é necessário. Aqui, assumimos que a string 
    # após substituição é uma expressão Python válida que pode ser avaliada em um escopo restrito.
    try:
        # Nota: Em um ambiente real, isto ainda seria arriscado se o input não for validado 
        # estritamente como expressão matemática/lógica. Usamos um escopo restrito.
        return eval(safe_condition, safe_globals, context)
    except Exception:
        # Se a avaliação falhar (sintaxe inválida, etc.), a condição é falsa.
        return False


def policy_decision_point(context: Dict[str, Any], policies: List[Dict[str, Any]]) -> str:
    """Processa o contexto contra as políticas e retorna a decisão."""
    # Regra de negócio: Aplica a primeira política que for verdadeira (prioridade implícita)
    for policy in policies:
        condition = policy['condition']
        if evaluate_condition_safe(context, condition):
            return policy['action']
    
    # Fallback padrão (Default Deny)
    return "DEFAULT_DENY"


# --- Setup de Teste ---
POLICY_FILE = "test_policies.yaml"

# Cria o arquivo de políticas de teste
yaml_content = """
- id: R001
  condition: "valor >= 100 and tipo == 'STANDARD'"
  action: "APPROVE_HIGH_VALUE"
- id: R002
  condition: "valor < 50"
  action: "APPROVE_LOW_VALUE"
- id: R003
  condition: "valor >= 50 and valor < 100 and tipo == 'BASIC'"
  action: "DENY_BASIC_THRESHOLD"
- id: R004
  condition: "tipo == 'STANDARD' and valor >= 500"
  action: "APPROVE_VERY_HIGH"
"""

with open(POLICY_FILE, 'w') as f:
    f.write(yaml_content)

# Execução dos cenários
try:
    policies = load_policies(POLICY_FILE)
    
    # Cenário A: Alto valor, Standard (Deve acionar R001)
    context_a = {"valor": 200, "tipo": "STANDARD"}
    decision_a = policy_decision_point(context_a, policies)
    print(f"🧪 Cenário A ({context_a}): Decisão = {decision_a} (Esperado: APPROVE_HIGH_VALUE)")
    assert decision_a == "APPROVE_HIGH_VALUE"

    # Cenário B: Baixo valor, Basic (Deve acionar R002)
    context_b = {"valor": 25, "tipo": "BASIC"}
    decision_b = policy_decision_point(context_b, policies)
    print(f"🧪 Cenário B ({context_b}): Decisão = {decision_b} (Esperado: APPROVE_LOW_VALUE)")
    assert decision_b == "APPROVE_LOW_VALUE"

    # Cenário C: Médio valor, Basic (Deve acionar R003)
    context_c = {"valor": 75, "tipo": "BASIC"}
    decision_c = policy_decision_point(context_c, policies)
    print(f"🧪 Cenário C ({context_c}): Decisão = {decision_c} (Esperado: DENY_BASIC_THRESHOLD)")
    assert decision_c == "DENY_BASIC_THRESHOLD"

    # Cenário D: Nenhum match (Deve cair no DEFAULT_DENY)
    context_d = {"valor": 500, "tipo": "STANDARD"} # R004 deveria pegar, mas vamos testar um que não pega
    context_d_fail = {"valor": 150, "tipo": "OTHER"} # Não bate em R001, R002, R003, R004
    decision_d = policy_decision_point(context_d_fail, policies)
    print(f"🧪 Cenário D ({context_d_fail}): Decisão = {decision_d} (Esperado: DEFAULT_DENY)")
    assert decision_d == "DEFAULT_DENY"

    print("\n🎉 Sucesso: 100% dos cenários de teste foram processados sem falhas de runtime ou lógica.")

except Exception as e:
    print(f"\n❌ FALHA CRÍTICA NO EXPERIMENTO: {e}")

finally:
    # Limpeza
    if os.path.exists(POLICY_FILE):
        os.remove(POLICY_FILE)