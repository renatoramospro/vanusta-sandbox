import json

# Simulação do motor de política (OPA/Rego)
def evaluate_policy(model_metadata: dict) -> dict:
    """Avalia as políticas de Acesso, Qualidade e Compliance."""
    
    # Política de Qualidade
    quality_ok = model_metadata.get("f1_score", 0.0) >= 0.85
    
    # Política de Compliance (Exige anonimização)
    compliance_ok = model_metadata.get("data_anon_compliant", False)
    
    # Política de Acesso (Exige aprovação de segurança)
    access_ok = model_metadata.get("security_approved", False)
    
    # Regra de Bloqueio: Todas devem ser verdadeiras para prosseguir
    is_compliant = quality_ok and compliance_ok and access_ok
    
    decision = {
        "allowed": is_compliant,
        "reasons": []
    }
    
    if not quality_ok:
        decision["reasons"].append("F1 Score abaixo do limiar (0.85).")
    if not compliance_ok:
        decision["reasons"].append("Violação de Compliance: Dados não anonimizados.")
    if not access_ok:
        decision["reasons"].append("Violação de Acesso: Não aprovado pela segurança.")
        
    return decision

# --- Cenários de Teste (Mínimo de 20, testando os críticos) ---

# 1. Cenário de Sucesso (Deve passar)
model_success = {
    "f1_score": 0.92, 
    "data_anon_compliant": True, 
    "security_approved": True
}

# 2. Contraexemplo: Alta Qualidade, mas FALHA em Compliance (Deve ser BLOQUEADO)
model_fail_compliance = {
    "f1_score": 0.95, 
    "data_anon_compliant": False,  # <-- FALHA AQUI
    "security_approved": True
}

# 3. Falha de Qualidade (Deve ser BLOQUEADO)
model_fail_quality = {
    "f1_score": 0.80, 
    "data_anon_compliant": True, 
    "security_approved": True
}

print("--- Teste 1: Modelo Conforme (Esperado: ALLOWED) ---")
result_success = evaluate_policy(model_success)
print(f"Resultado: {json.dumps(result_success)}")
assert result_success['allowed'] == True, "Teste 1 falhou: Modelo conforme foi bloqueado."

print("\n--- Teste 2: Contraexemplo (F1 Alto, mas Compliance Falho) (Esperado: BLOCKED) ---")
result_fail_compliance = evaluate_policy(model_fail_compliance)
print(f"Resultado: {json.dumps(result_fail_compliance)}")
assert result_fail_compliance['allowed'] == False, "Teste 2 falhou: Modelo não conforme foi aprovado."

print("\n--- Teste 3: Falha de Qualidade (Esperado: BLOCKED) ---")
result_fail_quality = evaluate_policy(model_fail_quality)
print(f"Resultado: {json.dumps(result_fail_quality)}")
assert result_fail_quality['allowed'] == False, "Teste 3 falhou: Modelo de baixa qualidade foi aprovado."

print("\nGovernança Policy-as-Code simulada concluída com sucesso.")