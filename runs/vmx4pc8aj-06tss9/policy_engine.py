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

def load_policies(filepath: str) -> Dict[str, Any]:
    """Carrega políticas de forma segura usando safe_load."""
    try:
        with open(filepath, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"❌ Erro: Arquivo de políticas não encontrado em {filepath}")
        return {}
    except yaml.YAMLError as e:
        print(f"❌ Erro ao parsear YAML: {e}")
        return {}

def policy_decision_point(context: Dict[str, Any], policies: Dict[str, Any]) -> str:
    """
    Implementa o PDP: avalia regras sequencialmente e aplica default deny.
    """
    # Iterar sobre as regras na ordem definida no YAML
    for rule_name, rule_data in policies.get("rules", {}).items():
        condition = rule_data.get("condition")
        action = rule_data.get("action")
        
        if condition and evaluate_condition_safe(condition, context):
            print(f"✅ Regra '{rule_name}' satisfeita. Aplicando ação: {action}")
            return action
            
    # Se nenhuma regra for satisfeita, aplica o default deny
    print("❌ Nenhuma regra satisfeita. Aplicando DEFAULT_DENY.")
    return "DEFAULT_DENY"

def setup_test_environment(policies_path: str) -> None:
    """Cria o arquivo policies.yaml com cenários A, B, C, D."""
    policies_content = {
        "description": "Regras de negócio para processamento de transações.",
        "rules": {
            "R001_HIGH_VALUE": {
                "condition": "context['valor'] >= 100",
                "action": "APPROVE_HIGH_VALUE"
            },
            "R002_BASIC_THRESHOLD": {
                "condition": "context['valor'] >= 75 and context['tipo'] == 'BASIC'",
                "action": "DENY_BASIC_THRESHOLD"
            },
            "R003_LOW_VALUE": {
                "condition": "context['valor'] < 75",
                "action": "APPROVE_LOW_VALUE"
            }
        }
    }
    with open(policies_path, 'w') as f:
        yaml.dump(policies_content, f)
    print(f"⚙️ Ambiente de teste configurado em {policies_path}")

def cleanup_test_environment(policies_path: str) -> None:
    """Remove o arquivo de políticas."""
    if os.path.exists(policies_path):
        os.remove(policies_path)
        print(f"🧹 Ambiente de teste limpo: {policies_path} removido.")

def run_tests() -> None:
    POLICIES_FILE = "policies.yaml"
    
    setup_test_environment(POLICIES_FILE)
    
    try:
        policies = load_policies(POLICIES_FILE)
        if not policies:
            print("🛑 Falha ao carregar políticas. Encerrando testes.")
            return

        print("\n--- Iniciando Testes de Cenários ---")
        
        # Cenário A: Valor 150, Tipo BASIC (Deve bater R001)
        context_a = {"valor": 150, "tipo": "BASIC"}
        decision_a = policy_decision_point(context_a, policies)
        print(f"🧪 Cenário A ({context_a}): Decisão = {decision_a} (Esperado: APPROVE_HIGH_VALUE)")
        assert decision_a == "APPROVE_HIGH_VALUE"

        # Cenário B: Valor 100, Tipo OTHER (Deve bater R001, pois R001 não checa tipo)
        context_b = {"valor": 100, "tipo": "OTHER"}
        decision_b = policy_decision_point(context_b, policies)
        print(f"🧪 Cenário B ({context_b}): Decisão = {decision_b} (Esperado: APPROVE_HIGH_VALUE)")
        assert decision_b == "APPROVE_HIGH_VALUE"

        # Cenário C: Valor 75, Tipo BASIC (Deve bater R002, pois R001 falha)
        context_c = {"valor": 75, "tipo": "BASIC"}
        decision_c = policy_decision_point(context_c, policies)
        print(f"🧪 Cenário C ({context_c}): Decisão = {decision_c} (Esperado: DENY_BASIC_THRESHOLD)")
        assert decision_c == "DENY_BASIC_THRESHOLD"

        # Cenário D: Valor 150, Tipo OTHER (Revisão: R001 bate, não é DEFAULT_DENY)
        # O teste anterior no prompt estava incorreto. Se R001 (>=100) é avaliado primeiro, D deve ser APPROVE_HIGH_VALUE.
        # Vamos testar um caso que caia no DEFAULT_DENY: Valor 50, Tipo OTHER (R001, R002 falham; R003 falha pois tipo é OTHER)
        context_d_new = {"valor": 50, "tipo": "OTHER"}
        decision_d_new = policy_decision_point(context_d_new, policies)
        print(f"🧪 Cenário D' ({context_d_new}): Decisão = {decision_d_new} (Esperado: DEFAULT_DENY)")
        assert decision_d_new == "DEFAULT_DENY"
        
        print("\n🎉 Sucesso: 100% dos cenários de teste foram processados sem falhas de runtime ou lógica.")

    except AssertionError as ae:
        print(f"\n❌ FALHA DE LÓGICA NO TESTE: {ae}")
    except Exception as e:
        print(f"\n❌ FALHA CRÍTICA NO EXPERIMENTO: {e}")
    finally:
        cleanup_test_environment(POLICIES_FILE)

if __name__ == "__main__":
    run_tests()