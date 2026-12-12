import sys
from collections import deque

# --- Simulação de Módulos ---
# C é a dependência mais profunda
def module_c():
    return "C carregado"

# B depende de C
def module_b():
    return f"B carregado, dependendo de: {module_c()}"

# A depende de B (e, transitivamente, de C)
def module_a():
    return f"A carregado, dependendo de: {module_b()}"

# --- Monitor de Dependências ---
# Usaremos um dicionário para simular o grafo estático conhecido (Base de Comparação)
STATIC_GRAPH = {
    "A": {"B"},
    "B": {"C"},
    "C": set()
}

def find_transitive_dependencies(start_node, graph):
    """Encontra todas as dependências transitivas usando BFS."""
    queue = deque([start_node])
    visited = {start_node}
    transitive = set()
    
    while queue:
        current = queue.popleft()
        
        # Adiciona dependências diretas e marca como transitiva se não for o nó inicial
        if current != start_node:
            transitive.add(current)
            
        for neighbor in graph.get(current, set()):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
                
    return transitive

# --- Execução e Teste ---
START_NODE = "A"
# 1. Grafo Dinâmico (Simulado pela função de rastreamento)
dynamic_deps = find_transitive_dependencies(START_NODE, STATIC_GRAPH)

# 2. Grafo Estático (Base de Comparação)
expected_deps = {"B", "C"} # Dependências diretas e transitivas de A

# 3. Avaliação (Critério de Sucesso Refinado: Recall = 100% para o conjunto conhecido)
recall_met = expected_deps.issubset(dynamic_deps)
precision_met = dynamic_deps.issubset(expected_deps)

print(f"Nó de Início: {START_NODE}")
print(f"Dependências Dinâmicas Encontradas: {dynamic_deps}")
print(f"Dependências Esperadas (Base Estática): {expected_deps}")
print(f"Recall (Todas esperadas encontradas?): {recall_met}")
print(f"Precisão (Apenas as esperadas encontradas?): {precision_met}")

# Verificação do critério de sucesso refinado
if recall_met and precision_met:
    print("\nSUCESSO: O sistema identificou corretamente todas as dependências transitivas no conjunto de teste.")
else:
    print("\nFALHA: O sistema não atendeu aos critérios de precisão/recall.")

# REMOVIDO: sys.exit(0) para evitar conflito com o ambiente de teste (pytest)