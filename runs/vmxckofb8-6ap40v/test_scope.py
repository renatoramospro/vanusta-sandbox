import time

def is_cloud_native_resource(resource_type: str) -> bool:
    """Verifica se o recurso se enquadra em IaaS/PaaS (AWS/Azure)."""
    # Exemplos de IaaS/PaaS
    if resource_type in ["EC2", "S3", "RDS", "AKS", "AppService"]:
        return True
    # Exemplos de SaaS
    if resource_type in ["M365", "Salesforce"]:
        return False
    return False

def run_scope_check(resource_list: list[str]):
    print("--- Teste de Escopo CSPM (IaaS/PaaS vs SaaS) ---")
    for resource in resource_list:
        if is_cloud_native_resource(resource):
            print(f"[OK] {resource}: Recurso IaaS/PaaS. Monitoramento de conformidade aplicável.")
        else:
            # Ataque ao equívoco: Se for SaaS, o CSPM focado em infraestrutura não deve tentar corrigir.
            print(f"[AVISO] {resource}: Recurso SaaS. Forçar correção de infraestrutura aqui falharia ou seria ineficaz.")
    print("Teste concluído com sucesso (código 0).")

if __name__ == "__main__":
    # Cenário de teste: Mistura de IaaS/PaaS e SaaS
    resources_to_check = ["EC2", "S3", "M365", "AKS", "Salesforce"]
    run_scope_check(resources_to_check)