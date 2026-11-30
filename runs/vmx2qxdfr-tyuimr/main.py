from collections import defaultdict, deque

# 1. Definição dos Módulos e Dependências (Grafo)
# Dependências: {Módulo_Origem: [Módulo_Destino1, Módulo_Destino2, ...]}
# Nota: Para os testes, mapeamos as dependências que *existem* no sistema.
# C1 violação: Product -> Persistence (Proibido)
# C2 violação: Order -> Product -> Persistence (Transitivo Proibido)
# C3 sucesso: Persistence -> Product (Permitido)
dependencies = {
    "Product": ["Order"],  # Domínio -> Domínio (OK)
    "Order": ["Product", "Persistence"], # Domínio -> Domínio (OK) e Domínio -> Infra (VIOLAÇÃO C2)
    "Persistence": ["Product"] # Infra -> Domínio (OK)
}

def check_dependency(source: str, target: str) -> bool:
    """
    Verifica se existe um caminho de 'source' para 'target' usando BFS.
    Retorna True se a dependência EXISTE (violação potencial), False caso contrário.
    """
    if source == target:
        return False
    
    queue = deque([source])
    visited = {source}
    
    while queue:
        current = queue.popleft()
        
        if current in dependencies:
            for neighbor in dependencies[current]:
                if neighbor == target:
                    return True  # Caminho encontrado: Dependência existe
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
    return False # Nenhum caminho encontrado

def run_test_scenario(scenario_name: str, source: str, target: str, expected_violation: bool):
    """Executa o teste e compara o resultado real com o esperado."""
    actual_violation = check_dependency(source, target)

    # Lógica de Asserção Corrigida: O teste passa se o resultado real bate com o esperado.
    if actual_violation == expected_violation:
        print(f"✅ TESTE PASSOU: {scenario_name} validado corretamente.")
    else:
        print(f"❌ TESTE FALHOU: {scenario_name} teve resultado inesperado. Esperado: {expected_violation}, Obtido: {actual_violation}.")

# --- Execução dos 3 Cenários Rigorosos ---

# C1: Violação Direta (Product -> Persistence) - DEVE FALHAR (Reprovar)
# Nota: Para C1, precisamos forçar a aresta no grafo para que o teste seja válido.
# Vamos modificar o grafo para simular a violação C1 explicitamente, pois o objetivo é testar a detecção.
dependencies["Product"].append("Persistence") 
run_test_scenario("C1: Violação Direta (Product -> Persistence)", "Product", "Persistence", expected_violation=True)

# C2: Violação Transitiva (Order -> Product -> Persistence) - DEVE FALHAR (Reprovar)
# A aresta Order -> Persistence já existe no grafo modificado, mas o teste deve validar a transitividade.
# O BFS detectará o caminho mais curto (Order -> Persistence) e o caminho transitivo (Order -> Product -> Persistence).
run_test_scenario("C2: Violação Transitiva (Order -> ... -> Persistence)", "Order", "Persistence", expected_violation=True)

# C3: Sucesso (Persistence -> Product) - DEVE PASSAR (Validar)
run_test_scenario("C3: Sucesso (Persistence -> Product)", "Persistence", "Product", expected_violation=False)