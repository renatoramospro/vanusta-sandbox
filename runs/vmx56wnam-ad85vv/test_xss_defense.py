import html
import pytest

# --- Funções de Simulação (Mocks do Core) ---
def simulate_vulnerable_endpoint(input_data):
    """Simula um endpoint que apenas reflete a entrada sem tratamento."""
    return f"<div>Bem-vindo, {input_data}</div>"

def simulate_secure_endpoint(input_data):
    """Simula um endpoint que aplica Output Encoding antes da reflexão."""
    encoded_data = html.escape(input_data)
    return f"<div>Bem-vindo, {encoded_data}</div>"

# Cenário de teste XSS conhecido
XSS_PAYLOAD = "<script>alert('XSS_SUCCESS')</script>"

# --- Testes Unitários (Estrutura correta para pytest) ---

def test_xss_vulnerability_detection():
    """Verifica se o payload é visível em um endpoint não mitigado."""
    vulnerable_output = simulate_vulnerable_endpoint(XSS_PAYLOAD)
    # Esperamos que o payload original esteja presente no output vulnerável
    assert "<script>" in vulnerable_output, "Falha: O payload não foi detectado como visível no endpoint vulnerável."

def test_xss_mitigation_effectiveness():
    """Verifica se o Output Encoding transforma o payload em entidades HTML."""
    secure_output = simulate_secure_endpoint(XSS_PAYLOAD)
    # Esperamos que o payload esteja codificado (ex: &lt;script&gt;)
    assert "&lt;script&gt;" in secure_output, "Falha: O Output Encoding não transformou o payload corretamente."

def test_overall_defense_success():
    """Verifica que a mitigação funcionou (seguro=True e vulnerável=False)."""
    vulnerable_output = simulate_vulnerable_endpoint(XSS_PAYLOAD)
    secure_output = simulate_secure_endpoint(XSS_PAYLOAD)

    # Lógica de verificação:
    # 1. O endpoint vulnerável DEVE conter o script (is_vulnerable = True)
    is_vulnerable = "<script>" in vulnerable_output
    # 2. O endpoint seguro NÃO DEVE conter o script (is_safe = True, pois está codificado)
    is_safe = "&lt;script&gt;" in secure_output

    # A asserção final deve ser: A mitigação funcionou (is_safe=True) E a vulnerabilidade foi detectada (is_vulnerable=True)
    # O critério de sucesso é que o payload NÃO execute, ou seja, is_safe deve ser True e is_vulnerable deve ser True (no sentido de que o payload *existe* no input, mas *não* executa no output).
    # Corrigindo a lógica do erro anterior: Queremos que o output seguro seja seguro (codificado) E que o output vulnerável seja, de fato, vulnerável (contém a tag).
    assert is_safe and is_vulnerable, "A mitigação de XSS falhou: ou o encoding não funcionou, ou o endpoint vulnerável não refletiu o payload."