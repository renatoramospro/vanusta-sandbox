import hashlib
import secrets
import base64

def generate_pkce_pair():
    # Gera um code verifier seguro (32-128 caracteres base64url)
    code_verifier = secrets.token_urlsafe(32)
    # Gera o code challenge usando SHA256
    code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode('utf-8')).digest()).decode('utf-8').rstrip('=')
    return code_verifier, code_challenge

def simulate_authorization_code_exchange(verifier, challenge):
    # Simula o backend validando o verifier contra o challenge recebido
    # Se o verifier não corresponder ao challenge registrado, a troca falha.
    
    # 1. Simulação de registro no servidor de autorização
    registered_challenge = challenge
    
    # 2. Simulação da troca de código (o cliente envia o verifier)
    received_verifier = verifier
    
    # 3. Validação de segurança
    calculated_challenge = base64.urlsafe_b64encode(hashlib.sha256(received_verifier.encode('utf-8')).digest()).decode('utf-8').rstrip('=')
    
    if calculated_challenge == registered_challenge:
        return True, "Token emitido com sucesso (Mitigação OK)"
    else:
        return False, "Falha na validação PKCE (Ataque mitigado)"

# --- Cenário de Teste 1: Fluxo Correto (Mitigação OK) ---
verifier_ok, challenge_ok = generate_pkce_pair()
success_ok, msg_ok = simulate_authorization_code_exchange(verifier_ok, challenge_ok)

# --- Cenário de Teste 2: Ataque de Interceptação/Replay (Verifier Incorreto) ---
# Um atacante intercepta o código, mas não tem o verifier original.
verifier_bad = secrets.token_urlsafe(32) # Verifier aleatório do atacante
success_bad, msg_bad = simulate_authorization_code_exchange(verifier_bad, challenge_ok)

# --- Cenário de Teste 3: SPA (Cliente Público) ---
# O fluxo PKCE é o padrão seguro para SPAs, eliminando a necessidade de segredos.
# O teste acima já valida este princípio.
success_spa, msg_spa = simulate_authorization_code_exchange(verifier_ok, challenge_ok)


# Resultado Observável
print(f"Cenário 1 (Fluxo Correto): Sucesso={success_ok}, Mensagem='{msg_ok}'")
print(f"Cenário 2 (Ataque Mitigado): Sucesso={success_bad}, Mensagem='{msg_bad}'")
print(f"Cenário 3 (SPA/Web): Sucesso={success_spa}, Mensagem='{msg_spa}'")

# Critério de Sucesso: Nenhum teste deve falhar (success deve ser True)
assert success_ok == True
assert success_bad == False # Esperamos falha para provar que o ataque foi mitigado
assert success_spa == True
print("\nValidação concluída: Mitigação de Session Hijacking comprovada nos cenários simulados.")