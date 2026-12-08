def validate_origin(request_origin, rp_id_configured):
    """Simula a validação de origem para mitigar Phishing."""
    if request_origin == rp_id_configured:
        return True, 200
    else:
        # Resultado observável esperado para bypass de origem
        return False, 403

def validate_challenge(challenge_received, nonce_store):
    """Simula a validação de desafio para mitigar Replay."""
    if challenge_received in nonce_store:
        # Resultado observável esperado para replay
        return False, 400
    else:
        # Simula sucesso e registro do nonce
        nonce_store.add(challenge_received)
        return True, 200

def validate_signature(challenge_expected, signature_data):
    """Simula a verificação criptográfica para mitigar MITM."""
    # Se o atacante alterou C -> C', a assinatura gerada para C' não validará contra C esperado.
    if signature_data == f"signed_for_{challenge_expected}":
        return True
    else:
        # Resultado observável esperado para falha de integridade
        return False

# --- Testes Simulados ---

# 1. Phishing Test
rp_id = "https://bank.com"
print("--- Teste 1: Phishing (Origin Spoofing) ---")
success, status = validate_origin("https://evil.com", rp_id)
print(f"Sucesso: {success}, Status: {status}")
assert status == 403, "Falha no Teste 1: Origin Mismatch não retornou 403"

# 2. Replay Test
nonce_store = set()
challenge_c1 = "C1_unique_nonce"
print("\n--- Teste 2: Replay/Cloning ---")
# Primeira tentativa (sucesso)
success, status = validate_challenge(challenge_c1, nonce_store)
print(f"Primeira tentativa: Sucesso: {success}, Status: {status}")
# Segunda tentativa (falha esperada)
success, status = validate_challenge(challenge_c1, nonce_store)
print(f"Segunda tentativa (Replay): Sucesso: {success}, Status: {status}")
assert status == 400, "Falha no Teste 2: Replay não retornou 400"

# 3. MITM Test
challenge_c = "C_original"
challenge_c_prime = "C_modified"
print("\n--- Teste 3: MITM (Challenge Integrity) ---")
# Tentativa com desafio original (sucesso)
success = validate_signature(challenge_c, f"signed_for_{challenge_c}")
print(f"Verificação com C original: {success}")
# Tentativa com desafio modificado (falha esperada)
success = validate_signature(challenge_c, f"signed_for_{challenge_c_prime}")
print(f"Verificação com C modificado: {success}")
assert success == False, "Falha no Teste 3: Alteração de desafio foi aceita"

print("\nTodos os 3 cenários de mitigação foram validados com resultados observáveis esperados.")