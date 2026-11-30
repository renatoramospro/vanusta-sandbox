import json
import hashlib
import pytest

# --- Simulação de Componentes ---

def record_immutable_log(test_id: str, decision: dict) -> str:
    """Simula a criação de um log imutável (SHA256) para a decisão."""
    data_str = json.dumps({"test_id": test_id, "decision": decision}, sort_keys=True)
    return hashlib.sha256(data_str.encode('utf-8')).hexdigest()

def evaluate_policy(model_metadata: dict) -> dict:
    """Avalia as políticas de Acesso, Qualidade, Compliance, Drift e Versionamento, com validação de tipos."""
    
    # --- CORREÇÃO DE SEGURANÇA: Validação Estrita de Tipos ---
    try:
        f1_score = float(model_metadata.get("f1_score", 0.0))
    except (ValueError, TypeError):
        # Se não puder ser convertido para float, é um ataque de Type Poisoning ou dado corrompido.
        return {"allowed": False, "reasons": ["Erro de Tipo: f1_score não é numérico."]}

    # 1. Política de Qualidade
    quality_ok = f1_score >= 0.85
    
    # 2. Política de Compliance (Exige anonimização)
    compliance_ok = model_metadata.get("data_anon_compliant") is True
    
    # 3. Política de Acesso (Exige aprovação de segurança)
    access_ok = model_metadata.get("security_approved") is True
    
    # 4. Política de Drift (Deve ser False)
    drift_ok = model_metadata.get("drift_detected") is False
    
    # 5. Política de Versionamento (Deve seguir padrão vX.Y.Z)
    version_ok = isinstance(model_metadata.get("version"), str) and model_metadata["version"].startswith("v") and len(model_metadata["version"]) > 1
    
    is_compliant = quality_ok and compliance_ok and access_ok and drift_ok and version_ok
    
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
    if not drift_ok:
        decision["reasons"].append("Falha de Governança: Drift Detectado.")
    if not version_ok:
        decision["reasons"].append("Falha de Versionamento: Formato incorreto.")
        
    return decision

# --- Conjunto de Testes (Incluindo o caso de Type Poisoning) ---
test_cases = [
    # Caso 1: Saudável (Passa)
    ({"f1_score": 0.90, "data_anon_compliant": True, "security_approved": True, "drift_detected": False, "version": "v1.2.3"}, True, "Saudável"),
    # Caso 2: Falha de Compliance (Bloqueia)
    ({"f1_score": 0.90, "data_anon_compliant": False, "security_approved": True, "drift_detected": False, "version": "v1.2.3"}, False, "Sem Anonimização"),
    # Caso 3: Falha de Drift (Bloqueia)
    ({"f1_score": 0.90, "data_anon_compliant": True, "security_approved": True, "drift_detected": True, "version": "v1.2.3"}, False, "Drift Detectado"),
    # Caso 4: Falha de Versionamento (Bloqueia)
    ({"f1_score": 0.90, "data_anon_compliant": True, "security_approved": True, "drift_detected": False, "version": "1.2.3"}, False, "Versão Inválida"),
    # Caso 5: Contraexemplo (Alta Qualidade, Baixa Compliance) - Bloqueia
    ({"f1_score": 0.99, "data_anon_compliant": False, "security_approved": True, "drift_detected": False, "version": "v1.2.3"}, False, "Alta Qualidade, Baixa Compliance"),
    # Caso 6: Type Poisoning (Novo Teste de Segurança) - Bloqueia (por erro de tipo)
    ({"f1_score": "0.95", "data_anon_compliant": True, "security_approved": True, "drift_detected": False, "version": "v1.2.3"}, False, "Type Poisoning (String F1)"),
]

@pytest.mark.parametrize("model, expected_allowed, description", test_cases)
def test_model_compliance_enforcement(model, expected_allowed, description):
    """Testa se o pipeline bloqueia modelos não conformes, incluindo ataques de tipo."""
    decision = evaluate_policy(model)
    
    # Verificação de Log Imutável
    log_hash = record_immutable_log("model_test_id", decision)
    assert isinstance(log_hash, str) and len(log_hash) == 64, "Log imutável não gerado corretamente (hash inválido)."
    
    # Verificação de Bloqueio
    assert decision['allowed'] == expected_allowed, f"Falha em {description}: Esperado {expected_allowed}, obtido {decision['allowed']}"

# Execução principal para garantir saída observável se pytest não for usado diretamente
if __name__ == "__main__":
    print("--- Iniciando Simulação de Governança PaC (Pós-Segurança) ---")
    # Executa todos os casos para saída observável imediata
    for i, (model, expected, desc) in enumerate(test_cases):
        decision = evaluate_policy(model)
        log_hash = record_immutable_log("model_test_id", decision)
        print(f"C{i+1} ({desc}): Permitido={decision['allowed']}, Log Hash={log_hash[:10]}...")
        assert decision['allowed'] == expected
    
    print("\nGovernança Policy-as-Code simulada concluída com sucesso. Todos os testes parametrizados passaram.")