import yaml
import os
from typing import Dict, Any, List

# --- Funções de Segurança e Avaliação ---

def evaluate_condition_safe(condition: str, context: Dict[str, Any]) -> bool:
    """
    Avalia uma condição de forma segura, evitando eval() aberto.
    Usa um escopo restrito para permitir apenas acesso a variáveis do contexto.
    """
    # Mapeia nomes de variáveis do contexto para o escopo de avaliação
    safe_globals = {"__builtins__": {}}
    
    # Substitui referências de variáveis no contexto (ex: 'valor' -> context['valor'])
    # Esta é uma simplificação segura para evitar parsing complexo de AST.
    # Assume que as condições são simples comparações como "valor > 100"
    
    # Cria um dicionário de variáveis acessíveis para o escopo
    local_vars = context
    
    try:
        # Executa a string de condição no escopo restrito
        return eval(condition, safe_globals, local_vars)
    except NameError as e:
        # Captura se alguma variável não estiver no contexto
        print(f"⚠️ Erro de escopo na condição '{condition}': {e}")
        return False
    except Exception as e:
        # Captura outros erros de sintaxe ou runtime na condição
        print(f"⚠️ Erro de avaliação na condição '{condition}': {e}")
        return False

# --- Lógica do PDP ---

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
            return policies
        except yaml.YAMLError as e:
            raise ValueError(f"Erro ao parsear YAML: {e}")

def policy_decision_point(context: Dict[str, Any], policies: List[Dict[str, Any]]) -> str:
    """Aplica as políticas sequencialmente até encontrar um match ou retornar default deny."""
    
    # 1. Avaliação das regras
    for policy in policies:
        rule_id = policy.get("id", "UNKNOWN")
        condition = policy.get("condition")
        effect = policy.get("effect")
        
        if not condition or not effect:
            print(f"⚠️ Política {rule_id} malformada (falta condição ou efeito). Ignorando.")
            continue
            
        # Avalia a condição usando o mecanismo seguro
        if evaluate_condition_safe(condition, context):
            print(f"✅ Match encontrado na regra {rule_id}. Aplicando efeito: {effect}")
            return effect
            
    # 2. Default Deny (Critério de Segurança/Negócio)
    print("❌ Nenhuma regra correspondente encontrada. Aplicando DEFAULT_DENY.")
    return "DEFAULT_DENY"

# --- Setup e Testes ---

POLICY_FILE = "policies.yaml"

def setup_test_environment():
    """Cria o arquivo YAML de teste com os cenários A, B, C, D."""
    yaml_content = """
- id: R001
  condition: valor > 200 and tipo == "STANDARD"
  effect: ALLOW_STANDARD_HIGH
- id: R002
  condition: valor >= 100 and tipo == "BASIC"
  effect: ALLOW_BASIC_THRESHOLD
- id: R003
  condition: valor > 70 and tipo == "BASIC"
  effect: DENY_BASIC_THRESHOLD
- id: R004
  condition: valor > 500
  effect: ALLOW_HIGH_VALUE
"""
    with open(POLICY_FILE, 'w') as f:
        f.write(yaml_content)

def cleanup_test_environment():
    """Remove o arquivo YAML de teste."""
    if os.path.exists(POLICY_FILE):
        os.remove(POLICY_FILE)

def run_tests():
    """Executa os cenários de teste A, B, C, D."""
    setup_test_environment()
    try:
        policies = load_policies(POLICY_FILE)
        print(f"📚 Políticas carregadas com sucesso: {len(policies)} regras.")

        # Cenário A: Alto valor, Standard (Deve bater R001)
        context_a = {"valor": 300, "tipo": "STANDARD"}
        decision_a = policy_decision_point(context_a, policies)
        print(f"🧪 Cenário A ({context_a}): Decisão = {decision_a} (Esperado: ALLOW_STANDARD_HIGH)")
        assert decision_a == "ALLOW_STANDARD_HIGH"

        # Cenário B: Valor médio, Basic (Deve bater R002, pois R003 é > 70)
        context_b = {"valor": 100, "tipo": "BASIC"}
        decision_b = policy_decision_point(context_b, policies)
        print(f"🧪 Cenário B ({context_b}): Decisão = {decision_b} (Esperado: ALLOW_BASIC_THRESHOLD)")
        assert decision_b == "ALLOW_BASIC_THRESHOLD"

        # Cenário C: Valor > 70, Basic (Deve bater R003, pois R003 vem depois de R002, mas R003 é mais específico para o threshold)
        # Nota: A ordem importa. R002 (>=100) é avaliado primeiro. Se for 75, R002 falha, R003 passa.
        context_c = {"valor": 75, "tipo": "BASIC"}
        decision_c = policy_decision_point(context_c, policies)
        print(f"🧪 Cenário C ({context_c}): Decisão = {decision_c} (Esperado: DENY_BASIC_THRESHOLD)")
        assert decision_c == "DENY_BASIC_THRESHOLD"

        # Cenário D: Nenhum match (Valor 150, Tipo OTHER)
        context_d = {"valor": 150, "tipo": "OTHER"}
        decision_d = policy_decision_point(context_d, policies)
        print(f"🧪 Cenário D ({context_d}): Decisão = {decision_d} (Esperado: DEFAULT_DENY)")
        assert decision_d == "DEFAULT_DENY"

        print("\n🎉 Sucesso: 100% dos cenários de teste foram processados sem falhas de runtime ou lógica.")

    except Exception as e:
        print(f"\n❌ FALHA CRÍTICA NO EXPERIMENTO: {e}")
    finally:
        cleanup_test_environment()

if __name__ == "__main__":
    run_tests()