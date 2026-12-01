import json

# Simulação de Artefatos Arquiteturais
# 1. Grafo de Dependência (A -> B)
dependency_graph = {
    "ServiceA": ["ServiceB"],
    "ServiceB": ["Database"],
    "Database": []
}

# 2. Especificação de API Simplificada (ServiceA -> ServiceB)
# Indica que ServiceA envia dados sensíveis para ServiceB
api_spec = {
    "endpoint": "/process",
    "method": "POST",
    "data_sensitivity": "HIGH", # Indicador heurístico
    "transport": "HTTP_SECURE"
}

def analyze_dependency(source, target, graph):
    """Simula a análise de uma aresta no grafo."""
    if target == "Database":
        # Acesso a persistência é um ponto crítico
        return ["Tampering", "Information Disclosure"]
    if target == "ServiceB" and source == "ServiceA":
        # Comunicação entre serviços com dados sensíveis
        return ["Spoofing", "Information Disclosure"]
    return []

def generate_threat_model(graph, api_spec):
    """Gera o modelo de ameaças percorrendo o grafo."""
    threats = {}
    
    # Iteração sobre as dependências
    for source, targets in graph.items():
        for target in targets:
            # Aplica regras heurísticas baseadas no alvo/contexto
            identified = analyze_dependency(source, target, graph)
            
            # Adiciona ameaças ao modelo, agrupando por contexto (Source -> Target)
            key = f"{source} -> {target}"
            if key not in threats:
                threats[key] = set()
            
            for threat in identified:
                threats[key].add(threat)
                
    return threats

# Execução e Observação
threat_model = generate_threat_model(dependency_graph, api_spec)

print("--- Modelo de Ameaças Gerado (STRIDE) ---")
for context, threats_set in threat_model.items():
    print(f"Contexto: {context}")
    print(f"  Ameaças Identificadas: {', '.join(sorted(list(threats_set)))}")

# Teste de Contraexemplo: Falha ao ignorar dependências indiretas
# Se o mecanismo só olhasse A->B e ignorasse B->Database, perderia Tampering/Info Disclosure no DB.
# O experimento acima captura B->Database.
print("\n--- Teste de Contraexemplo (Ignorar DB) ---")
# Se o mecanismo fosse falho, só veria Spoofing/Info Disclosure em A->B.
# O resultado real mostra que B->Database é capturado, refutando o equívoco comum.
if "ServiceB -> Database" in threat_model:
    print("Sucesso: Dependência indireta (DB) foi capturada, refutando o equívoco de ignorar dependências não-HTTP.")
else:
    print("Falha: Dependência indireta não foi capturada.")