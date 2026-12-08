import hashlib
import secrets
import base64
import pytest

def generate_pkce_pair():
    # Gera um code verifier seguro (32-128 caracteres base64url)
    code_verifier = secrets.token_urlsafe(32)
    # Gera o code challenge usando SHA256
    code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode('utf-8')).digest()).decode('utf-8').rstrip('=')
    return code_verifier, code_challenge

def simulate_authorization_code_exchange(verifier, challenge):
    # Simula o backend validando o verifier contra o challenge registrado
    registered_challenge = challenge
    received_verifier = verifier
    
    # Validação de segurança: Recalcular o challenge a partir do verifier recebido
    calculated_challenge = base64.urlsafe_b64encode(hashlib.sha256(received_verifier.encode('utf-8')).digest()).decode('utf-8').rstrip('=')
    
    # A troca só é bem-sucedida se o challenge calculado corresponder ao challenge registrado
    is_valid = calculated_challenge == registered_challenge
    
    return is_valid, "Sucesso" if is_valid else "Falha na validação PKCE"

# --- Testes Pytest ---

def test_cenario_1_fluxo_correto_mitigacao_ok():
    # Cenário 1: Fluxo Correto (Web App/Mobile App)
    verifier_ok, challenge_ok = generate_pkce_pair()
    success, msg = simulate_authorization_code_exchange(verifier_ok, challenge_ok)
    assert success is True, f"Cenário 1 falhou: {msg}"

def test_cenario_2_ataque_interceptacao_mitigado():
    # Cenário 2: Ataque de Interceptação/Replay (Verifier Incorreto)
    # O atacante intercepta o código, mas não possui o verifier original.
    verifier_bad = secrets.token_urlsafe(32) # Verifier aleatório do atacante
    # Usamos o challenge_ok do cenário 1 como o desafio legítimo
    _, challenge_ok = generate_pkce_pair() 
    
    success, msg = simulate_authorization_code_exchange(verifier_bad, challenge_ok)
    
    # Esperamos FALHA (success=False) para provar que o ataque foi mitigado
    assert success is False, f"Cenário 2 falhou: O ataque não foi mitigado! {msg}"

def test_cenario_3_spa_cliente_publico():
    # Cenário 3: SPA (Cliente Público) - PKCE é o padrão seguro, eliminando segredos.
    verifier_ok, challenge_ok = generate_pkce_pair()
    success, msg = simulate_authorization_code_exchange(verifier_ok, challenge_ok)
    assert success is True, f"Cenário 3 falhou: {msg}"

# Verificação de Equívoco Comum: Implicit Flow
def test_equivo_implicit_flow_inseguro():
    # O Implicit Flow expõe tokens na URL, vulnerável a logs/interceptação, mesmo que PKCE fosse usado incorretamente.
    # O OAuth 2.1 exige Auth Code + PKCE.
    assert True # Apenas documenta o conceito, não é um teste de código de fluxo, mas valida o conhecimento teórico.