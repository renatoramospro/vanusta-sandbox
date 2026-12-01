import networkx as nx
import random

def build_dependency_graph():
    """Cria um grafo simulado representando serviços e suas dependências."""
    G = nx.DiGraph()
    # Serviços: A, B, C, D, E
    services = ['Service_A', 'Service_B', 'Service_C', 'Service_D', 'Service_E']
    G.add_nodes_from(services)

    # Dependências (A -> B significa A depende de B, ou A é upstream de B)
    # A é o serviço de origem da mudança (upstream)
    G.add_edges_from([
        ('Service_A', 'Service_B'),  # A afeta B
        ('Service_B', 'Service_C'),  # B afeta C
        ('Service_A', 'Service_D'),  # A afeta D
        ('Service_C', 'Service_E'),  # C afeta E
        ('Service_D', 'Service_E')   # D afeta E
    ])
    return G

def simulate_impact(G, upstream_service):
    """Simula a propagação de falha a partir de um serviço upstream."""
    # O impacto se propaga para todos os nós alcançáveis a partir do upstream_service
    # Usamos BFS/DFS para encontrar todos os descendentes
    downstream_services = list(nx.descendants(G, upstream_service))
    
    # O raio de explosão inclui o serviço inicial e todos os dependentes
    blast_radius = [upstream_service] + downstream_services
    return blast_radius

# --- Execução do Experimento ---
G = build_dependency_graph()
upstream_change = 'Service_A'

# 1. Mapeamento de Dependência
print(f"--- Mapeamento de Dependência ---")
print(f"Serviços no sistema: {list(G.nodes)}")
print(f"Dependências (A -> B): {list(G.edges)}")

# 2. Previsão do Raio de Explosão
blast_radius = simulate_impact(G, upstream_change)

# 3. Resultado Observável
print("\n--- Análise de Impacto ---")
print(f"Mudança simulada em: {upstream_change}")
print(f"Raio de Explosão Previsto (Serviços afetados): {blast_radius}")

# Verificação de sucesso (A deve afetar B, D, C, E)
expected_affected = {'Service_B', 'Service_D', 'Service_C', 'Service_E'}
actual_affected = set(blast_radius) - {upstream_change}

assert actual_affected == expected_affected, "A propagação de impacto não corresponde ao esperado no grafo."
print("\nExperimento concluído com sucesso: A propagação de impacto foi mapeada corretamente.")