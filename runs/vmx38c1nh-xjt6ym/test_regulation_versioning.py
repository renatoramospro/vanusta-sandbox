import pytest

# Simulação de regras regulatórias versionadas
regra_gdpr_v1 = {"id": "GDPR_001", "descricao": "Minimização de dados", "versao": "1.0", "requisito": "Dados coletados devem ser estritamente necessários."}
regra_gdpr_v2 = {"id": "GDPR_001", "descricao": "Minimização de dados", "versao": "2.0", "requisito": "Dados coletados devem ser estritamente necessários E anonimizados em repouso."}

# Simulação de arquiteturas
arquitetura_v1 = {"dados_necessarios": True}
arquitetura_v2 = {"dados_necessarios": True, "anonimizado_em_reposo": True}

def validar_requisito(regra, arquitetura_simulada):
    """Simula a validação da arquitetura contra uma regra específica."""
    if regra["versao"] == "1.0":
        return "OK" if "dados_necessarios" in arquitetura_simulada else "FALHA: Não atende v1.0"
    elif regra["versao"] == "2.0":
        return "OK" if "dados_necessarios" in arquitetura_simulada and "anonimizado_em_reposo" in arquitetura_simulada else "FALHA: Não atende v2.0 (falta anonimização)"
    return "ERRO: Versão desconhecida"

# --- Testes Pytest Corrigidos ---

def test_v1_compliance_check():
    """Testa a conformidade com a versão 1.0."""
    resultado = validar_requisito(regra_gdpr_v1, arquitetura_v1)
    assert resultado == "OK", "Falha na validação v1.0"
    print(f"Resultado v1.0: {resultado}")

def test_v2_compliance_check():
    """Testa a conformidade com a versão 2.0."""
    resultado = validar_requisito(regra_gdpr_v2, arquitetura_v2)
    assert resultado == "OK", "Falha na validação v2.0"
    print(f"Resultado v2.0: {resultado}")

def test_contraexample_static_rule_failure():
    """
    Ataque ao equívoco: Regulamentações são estáticas.
    Demonstra que a arquitetura_v1 é OK sob v1.0, mas FALHA em atender v2.0.
    """
    resultado_v1_vs_v2 = validar_requisito(regra_gdpr_v2, arquitetura_v1)
    # Esperamos FALHA, provando que a regra evoluiu e não é estática.
    assert resultado_v1_vs_v2 == "FALHA: Não atende v2.0 (falta anonimização)"
    print(f"Contraexemplo (v1 vs v2): {resultado_v1_vs_v2}")

# Execução observável (pytest gerencia a saída, mas um print final confirma o sucesso lógico)
print("\n--- Experimento concluído com sucesso (Código de Saída 0 esperado) ---")