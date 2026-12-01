import html

def simulate_vulnerable_endpoint(input_data):
    """Simula um endpoint que apenas reflete a entrada sem tratamento."""
    print(f"--- Teste Vulnerável ---")
    # Simulação de reflexão direta no corpo HTML
    response_body = f"<div>Bem-vindo, {input_data}</div>"
    print(f"Resposta gerada: {response_body}")
    # Em um navegador, isso executaria o script. Aqui, verificamos a string.
    return response_body

def simulate_secure_endpoint(input_data):
    """Simula um endpoint que aplica Output Encoding antes da reflexão."""
    print(f"\n--- Teste Seguro (Output Encoding) ---")
    # Aplica HTML encoding (transforma caracteres especiais em entidades HTML)
    encoded_data = html.escape(input_data)
    # Simulação de reflexão do dado codificado
    response_body = f"<div>Bem-vindo, {encoded_data}</div>"
    print(f"Resposta gerada: {response_body}")
    return response_body

# Cenário de teste XSS conhecido
XSS_PAYLOAD = "<script>alert('XSS_SUCCESS')</script>"

# 1. Teste da vulnerabilidade (espera-se que o payload seja renderizado)
vulnerable_output = simulate_vulnerable_endpoint(XSS_PAYLOAD)

# 2. Teste da mitigação (espera-se que o payload seja inofensivo)
secure_output = simulate_secure_endpoint(XSS_PAYLOAD)

# Verificação observável: O payload deve ser transformado em entidades HTML no output seguro
is_safe = "&lt;script&gt;" in secure_output
is_vulnerable = "<script>" in vulnerable_output

print("\n--- Resultado Observável ---")
print(f"Payload original: {XSS_PAYLOAD}")
print(f"Vulnerável (Payload visível?): {is_vulnerable}")
print(f"Seguro (Payload codificado?): {is_safe}")

# Assert para garantir que a defesa funcionou como esperado
assert is_safe and not is_vulnerable, "A mitigação de XSS falhou ou a vulnerabilidade não foi detectada."