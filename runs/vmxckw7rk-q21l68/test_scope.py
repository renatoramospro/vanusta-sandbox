import pytest

# Função de negócio que deve ser testada
def is_cloud_native_resource(resource_type: str) -> bool:
    """Verifica se o recurso se enquadra em IaaS/PaaS (AWS/Azure)."""
    # Exemplos de IaaS/PaaS
    if resource_type in ["EC2", "S3", "RDS", "AKS", "AppService"]:
        return True
    # Exemplos de SaaS
    if resource_type in ["M365", "Salesforce"]:
        return False
    return False

# Teste unitário para validar a delimitação de escopo (Ataque ao equívoco)
def test_scope_identification():
    """Testa a correta distinção entre IaaS/PaaS e SaaS."""
    # Caso IaaS/PaaS (Deve ser True)
    assert is_cloud_native_resource("EC2") == True
    assert is_cloud_native_resource("S3") == True
    
    # Caso SaaS (Deve ser False) - Ataque ao equívoco "IaaS = tudo na nuvem"
    assert is_cloud_native_resource("M365") == False
    assert is_cloud_native_resource("Salesforce") == False
    
    # Caso desconhecido (Deve ser False)
    assert is_cloud_native_resource("UnknownService") == False

# Função de demonstração (opcional, mas útil para saída observável se não for via pytest)
def run_scope_check_demo():
    print("\n--- Demonstração de Escopo CSPM (IaaS/PaaS vs SaaS) ---")
    resources_to_check = ["EC2", "S3", "M365", "AKS", "Salesforce"]
    for resource in resources_to_check:
        if is_cloud_native_resource(resource):
            print(f"[OK] {resource}: Recurso IaaS/PaaS. Monitoramento de conformidade aplicável.")
        else:
            # Valida a restrição de escopo
            print(f"[AVISO] {resource}: Recurso SaaS. Forçar correção de infraestrutura aqui falharia ou seria ineficaz.")
    print("Demonstração concluída com sucesso.")

if __name__ == "__main__":
    # Executa a demonstração para garantir saída observável além do relatório do pytest
    run_scope_check_demo()