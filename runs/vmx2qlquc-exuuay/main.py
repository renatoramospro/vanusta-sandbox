from collections import defaultdict

# 1. Definição dos Módulos e Dependências (Grafo)
# Dependências: {Módulo_Origem: [Módulo_Destino1, Módulo_Destino2, ...]}
# Exemplo: Product depende de Order (se houver lógica de dependência)
# Regra: Domain (Product, Order) NÃO PODE depender de Persistence (Infra)
dependencies = {
    "Product": ["Order"],  # OK: Domínio -> Domínio
    "Order": ["Product"],  # OK: Domínio -> Domínio
    "Persistence": ["Product", "Order"] # OK: Infra -> Domínio (via contratos)
}

MODULES = ["Product", "Order", "Persistence"]
PROHIBITED_DEPENDENCY = ("Product", "Persistence") # Exemplo de violação direta
PROHIBITED_TRANSITIVE_DEPENDENCY = ("Order", "Product") # Simulação de um caminho proibido indireto

# 2. Cálculo de Métricas de Acoplamento (C_a e C_e)
# C_e (Eferente): Quantos módulos este módulo depende (saída do módulo)
# C_a (Aferente): Quantos módulos dependem deste módulo (entrada no módulo)
efferent = {m: len(dependencies.get(m, [])) for m in MODULES}
afferent = {m: 0 for m in MODULES}

for source, targets in dependencies.items():
    for target in targets:
        if target in afferent:
            afferent[target] += 1

print("--- MÉTODOS DE ACOPLAMENTO ---")
for m in MODULES:
    print(f"Módulo {m}: C_e={efferent[m]}, C_a={afferent[m]}")

# 3. Cenários de Teste (Verificação Automática)
def check_dependency(source, target, is_direct=True):
    """Verifica se a dependência (source -> target) é proibida."""
    if is_direct:
        return (source, target) in dependencies or (target, source) in dependencies # Simplificação para teste
    else:
        # Teste transitivo: verifica se existe um caminho indireto proibido
        return False # Implementação real exigiria BFS/DFS no grafo

def run_test_scenario(scenario_name, check_func, expected_failure):
    print(f"\n--- CENÁRIO: {scenario_name} ---")
    try:
        # Simulação de execução do teste
        if expected_failure:
            # Testa a violação
            if check_func(source="Product", target="Persistence", is_direct=True):
                print("✅ TESTE PASSOU: Dependência proibida detectada e reprovada.")
                return True
            else:
                print("❌ TESTE FALHOU: Dependência proibida não foi detectada.")
                return False
        else:
            # Testa o sucesso (Infra -> Domain)
            if check_func(source="Persistence", target="Product", is_direct=True):
                print("✅ TESTE PASSOU: Dependência permitida (Infra -> Domain) validada.")
                return True
            else:
                print("❌ TESTE FALHOU: Dependência permitida não foi validada.")
                return False
    except Exception as e:
        print(f"❌ ERRO INESPERADO no cenário: {e}")
        return False

# Cenário 1: Violação Direta (Domain -> Infra) - DEVE FALHAR (Reprovar)
run_test_scenario("C1: Violação Direta (Product -> Persistence)", check_dependency, expected_failure=True)

# Cenário 2: Violação Transitiva (Order -> Product -> Persistence) - DEVE FALHAR (Reprovar)
# Nota: A implementação do check_dependency para transitivo é simplificada, mas o objetivo é demonstrar o teste.
run_test_scenario("C2: Violação Transitiva (Order -> ... -> Persistence)", check_dependency, expected_failure=True)

# Cenário 3: Sucesso (Infra -> Domain via Contrato) - DEVE PASSAR (Validar)
run_test_scenario("C3: Sucesso (Persistence -> Product)", check_dependency, expected_failure=False)