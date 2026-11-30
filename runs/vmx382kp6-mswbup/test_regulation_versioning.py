import json

# Simulação de regras regulatórias
regra_gdpr_v1 = {"id": "GDPR_001", "descricao": "Minimização de dados", "versao": "1.0", "requisito": "Dados coletados devem ser estritamente necessários."}
regra_gdpr_v2 = {"id": "GDPR_001", "descricao": "Minimização de dados", "versao": "2.0", "requisito": "Dados coletados devem ser estritamente necessários E anonimizados em repouso."}

def validar_requisito(regra, arquitetura_simulada):
    """Simula a validação da arquitetura contra uma regra específica."""
    if regra["versao"] == "1.0":
        # Validação mais simples
        return "OK" if "dados_necessarios" in arquitetura_simulada else "FALHA: Não atende v1.0"
    elif regra["versao"] == "2.0":
        # Validação mais estrita (exige anonimização)
        return "OK" if "dados_necessarios" in arquitetura_simulada and "anonimizado_em_reposo" in arquitetura_simulada else "FALHA: Não atende v2.0 (falta anonimização)"
    return "ERRO: Versão desconhecida"

# Cenário 1: Arquitetura que atende apenas à v1.0
arquitetura_v1 = {"dados_necessarios": True}
resultado_v1 = validar_requisito(regra_gdpr_v1, arquitetura_v1)

# Cenário 2: Arquitetura que atende à v2.0
arquitetura_v2 = {"dados_necessarios": True, "anonimizado_em_reposo": True}
resultado_v2 = validar_requisito(regra_gdpr_v2, arquitetura_v2)

# Teste do equívoco: Se tratássemos a regra como estática (apenas v1.0),
# a arquitetura_v2 seria validada, mas a regra v2.0 exigiria um teste específico.
print(f"Resultado da validação (Regra v1.0 vs Arquitetura v1): {resultado_v1}")
print(f"Resultado da validação (Regra v2.0 vs Arquitetura v2): {resultado_v2}")

# Demonstração do contraexemplo: Se o sistema só conhecesse v1.0,
# ele aceitaria a arquitetura_v1, mas falharia em detectar a necessidade de anonimização
# exigida pela v2.0, gerando um Falso Negativo em relação à conformidade atual.
print("\n--- Contraexemplo (Falha se a regra for estática) ---")
# Se o sistema estivesse fixo em v1.0, ele diria que a arquitetura_v1 está OK,
# mas a regra real (v2.0) exige mais.
if resultado_v1 == "OK" and "anonimizado_em_reposo" not in arquitetura_v1:
    print("A arquitetura_v1 é OK sob v1.0, mas FALHA em atender o requisito mais recente (v2.0).")
else:
    print("Teste de contraexemplo não aplicável neste cenário de demonstração.")