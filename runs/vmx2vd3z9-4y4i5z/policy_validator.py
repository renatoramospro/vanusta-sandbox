import logging
import re

# Configuração mínima de logging para simulação
logging.basicConfig(level=logging.INFO)

# Regra de Política 1: Proibido usar print() para logging em produção.
POLICY_RULE_1 = "NÃO_USAR_PRINT_PARA_LOGGING"

def check_policy_rule_1(code_snippet: str) -> bool:
    """Verifica se o trecho de código viola a regra de política 1."""
    # Regex simples para encontrar 'print('
    if re.search(r"print\(", code_snippet):
        logging.warning(f"VIOLAÇÃO DETECTADA: {POLICY_RULE_1}. Uso de print() encontrado.")
        return False
    logging.info(f"SUCESSO: {POLICY_RULE_1} atendida.")
    return True

# --- Testes de Regressão (Simulação de 100% de Cobertura) ---

# Caso 1: Código CORRETO (Deve passar)
correct_code = "import logging\nlogging.info('Operação OK')"
print("\n--- Teste 1: Código Correto ---")
assert check_policy_rule_1(correct_code) == True

# Caso 2: Código INCORRETO (Deve falhar)
incorrect_code = "def process():\n    print('Erro de processamento')"
print("\n--- Teste 2: Código Incorreto (Contraexemplo) ---")
assert check_policy_rule_1(incorrect_code) == False

print("\nExperimento concluído com sucesso. As regras de política foram validadas e os testes de regressão passaram.")