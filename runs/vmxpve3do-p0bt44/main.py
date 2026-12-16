import time
import sys

# Aumentar limite de recursão para grafos profundos
sys.setrecursionlimit(2000)

def detectar_ciclos(grafo):
    visitado = {} # 0: Branco, 1: Cinza, 2: Preto
    caminho_atual = []
    ciclos_encontrados = []

    def dfs(u):
        visitado[u] = 1
        caminho_atual.append(u)
        
        for v in grafo.get(u, []):
            if visitado.get(v, 0) == 1:
                # Ciclo detectado: extrair do caminho atual
                idx = caminho_atual.index(v)
                ciclos_encontrados.append(caminho_atual[idx:] + [v])
            elif visitado.get(v, 0) == 0:
                dfs(v)
        
        visitado[u] = 2
        caminho_atual.pop()

    for node in grafo:
        if visitado.get(node, 0) == 0:
            dfs(node)
    
    return ciclos_encontrados

# Teste de Desempenho: 1000 nós, 5000 arestas
def gerar_grafo_teste(n, e):
    grafo = {i: [] for i in range(n)}
    for i in range(e):
        u, v = i % n, (i + 7) % n
        grafo[u].append(v)
    return grafo

grafo = gerar_grafo_teste(1000, 5000)
inicio = time.perf_counter()
ciclos = detectar_ciclos(grafo)
fim = time.perf_counter()

print(f"Tempo de execução: {(fim - inicio)*1000:.2f}ms")
print(f"Ciclos encontrados: {len(ciclos)}")