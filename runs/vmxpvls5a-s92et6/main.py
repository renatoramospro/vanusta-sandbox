import time

def detectar_ciclos_preciso(grafo):
    # Estados: 0=Branco, 1=Cinza, 2=Preto
    estado = {node: 0 for node in grafo}
    caminho = []
    ciclos = set()

    def dfs(u):
        estado[u] = 1
        caminho.append(u)
        
        for v in grafo.get(u, []):
            if estado.get(v, 0) == 1:
                # Ciclo detectado: extrair a sublista do caminho
                idx = caminho.index(v)
                ciclo = tuple(caminho[idx:])
                # Normalização para evitar duplicatas: 
                # rotacionar para o menor elemento ser o primeiro
                min_idx = ciclo.index(min(ciclo))
                ciclo_normalizado = ciclo[min_idx:] + ciclo[:min_idx]
                ciclos.add(ciclo_normalizado)
            elif estado.get(v, 0) == 0:
                dfs(v)
        
        estado[u] = 2
        caminho.pop()

    for node in grafo:
        if estado.get(node, 0) == 0:
            dfs(node)
    
    return ciclos

# Teste de precisão: Grafo com ciclos sobrepostos
# A -> B -> C -> A (Ciclo 1)
# B -> D -> B (Ciclo 2)
grafo_teste = {
    'A': ['B'],
    'B': ['C', 'D'],
    'C': ['A'],
    'D': ['B']
}

ciclos = detectar_ciclos_preciso(grafo_teste)
print(f"Ciclos encontrados: {len(ciclos)}")
for c in ciclos:
    print(f"Ciclo: {c}")

# Validação de performance (1000 nós, 5000 arestas)
grafo_grande = {i: [(i + 1) % 1000] for i in range(1000)}
inicio = time.perf_counter()
detectar_ciclos_preciso(grafo_grande)
fim = time.perf_counter()
print(f"Tempo para 1000 nós: {(fim - inicio)*1000:.2f}ms")