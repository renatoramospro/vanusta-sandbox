import json

# Simulação de Artefatos Arquiteturais CORRIGIDOS
# 1. Grafo de Dependência (Inclui Mensageria e Ciclo)
# Ciclo: ServiceA -> ServiceB -> ServiceA
# Mensageria: ServiceB -> MessageQueue -> ServiceC
dependency_graph_corrected = {
    "ServiceA": ["ServiceB"],
    "ServiceB": ["ServiceA", "MessageQueue"], # Ciclo e Mensageria
    "ServiceC": ["Database"],
    "Database": []
}

# 2. Tipagem de Nós (Crucial para heurísticas contextuais)
node_types = {
    "ServiceA": "Service",
    "ServiceB": "Service",
    "ServiceC": "Service",
    "Database": "DataStore",
    "MessageQueue": "MessageQueue"
}

# 3. Especificação de API Simplificada (Contexto de Mensageria)
api_spec_messaging = {
    "endpoint": "EventPublish",
    "method": "PUBLISH",
    "data_sensitivity": "HIGH",
    "transport": "ASYNC_BROKER" # Indica fronteira de confiança
}

def has_cycle(graph, start_node):
    """Verifica se existe um ciclo a partir de um nó usando DFS."""
    visited = set()
    recursion_stack = set()

    def dfs_cycle_check(node):
        visited.add(node)
        recursion_stack.add(node)

        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                if dfs_cycle_check(neighbor):
                    return True
            elif neighbor in recursion_stack:
                # Ciclo detectado
                return True
        
        recursion_stack.remove(node)
        return False

    # Verifica todos os nós para garantir cobertura total
    for node in graph:
        if node not in visited:
            if dfs_cycle_check(node):
                return True
    return False

def analyze_dependency_corrected(source, target, graph, node_types, api_spec):
    """Aplica regras heurísticas baseadas no TIPO do nó e no CONTEXTO da API."""
    threats = set()
    
    # Heurística 1: Acesso a Persistência
    if node_types.get(target) == "DataStore":
        threats.update(["Tampering", "Information Disclosure"])
        
    # Heurística 2: Comunicação Assíncrona/Mensageria (Cruzamento de Fronteira de Confiança)
    if node_types.get(target) == "MessageQueue" and api_spec.get("transport") == "ASYNC_BROKER":
        # Este é o ponto crítico do Testador: salto de zona de confiança
        threats.update(["Spoofing", "Elevation of Privilege"])
        
    # Heurística 3: Comunicação entre Serviços com Dados Sensíveis (Geral)
    if node_types.get(source) == "Service" and node_types.get(target) == "Service" and api_spec.get("data_sensitivity") == "HIGH":
        threats.update(["Spoofing", "Information Disclosure"])
        
    return list(threats)

def generate_threat_model_corrected(graph, node_types, api_spec):
    """Gera o modelo de ameaças, verificando ciclos e aplicando heurísticas tipadas."""
    threats = {}
    
    # 1. Verificação de Ciclo
    has_cycle = has_cycle(graph, "ServiceA")
    if has_cycle:
        print("ALERTA DE ARQUITETURA: Ciclo de dependência detectado. Risco elevado de Deadlock/DoS.")
        
    # 2. Geração de Ameaças
    for source, targets in graph.items():
        for target in targets:
            identified = analyze_dependency_corrected(source, target, graph, node_types, api_spec)
            
            key = f"{source} -> {target}"
            if key not in threats:
                threats[key] = set()
            
            for threat in identified:
                threats[key].add(threat)
                
    return threats

# Execução e Observação
threat_model_corrected = generate_threat_model_corrected(
    dependency_graph_corrected, node_types, api_spec_messaging
)

print("\n--- Modelo de Ameaças Corrigido Gerado (STRIDE) ---")
for context, threats_set in threat_model_corrected.items():
    print(f"Contexto: {context}")
    print(f"  Ameaças Identificadas: {', '.join(sorted(list(threats_set)))}")

# Teste de Sucesso do Testador: Mensageria e Fronteira de Confiança
if "ServiceB -> MessageQueue" in threat_model_corrected and \
   "Elevation of Privilege" in threat_model_corrected["ServiceB -> MessageQueue"]:
    print("\nSUCESSO: Cenário de Mensageria/Fronteira de Confiança tratado corretamente, disparando EoP.")
else:
    print("\nFALHA: Cenário de Mensageria/Fronteira de Confiança não disparou EoP.")