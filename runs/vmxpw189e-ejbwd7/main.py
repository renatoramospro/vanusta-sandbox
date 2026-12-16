import time
import sys

def detectar_ciclos_iterativo(grafo):
    # Estados: 0=Branco (não visitado), 1=Cinza (na pilha), 2=Preto (visitado)
    estado = {node: 0 for node in grafo}
    parent = {node: None for node in grafo}
    ciclos = set()

    for start_node in grafo:
        if estado[start_node] != 0:
            continue
            
        # Pilha armazena (nó, iterador_de_vizinhos)
        stack = [(start_node, iter(grafo.get(start_node, [])))]
        estado[start_node] = 1
        
        while stack:
            u, vizinhos = stack[-1]
            try:
                v = next(vizinhos)
                if estado.get(v, 0) == 1:
                    # Ciclo detectado: reconstruir caminho a partir da pilha
                    caminho_atual = [item[0] for item in stack]
                    idx = caminho_atual.index(v)
                    ciclo = tuple(caminho_atual[idx:])
                    # Normalização canônica
                    min_idx = ciclo.index(min(ciclo))
                    ciclos.add(ciclo[min_idx:] + ciclo[:min_idx])
                elif estado.get(v, 0) == 0:
                    estado[v] = 1
                    stack.append((v, iter(grafo.get(v, []))))
            except StopIteration:
                estado[u] = 2
                stack.pop()
    return ciclos

# Teste de Stress: Caminho linear de 2000 nós (excede limite de recursão padrão)
grafo_grande = {i: [i + 1] for i in range(2000)}
grafo_grande[2000] = [0] # Fecha o ciclo

inicio = time.perf_counter()
ciclos = detectar_ciclos_iterativo(grafo_grande)
fim = time.perf_counter()

print(f"Ciclos encontrados: {len(ciclos)}")
print(f"Tempo de execução: {(fim - inicio)*1000:.2f}ms")

# Validação de precisão
assert len(ciclos) == 1, "Deveria encontrar exatamente 1 ciclo"
assert (fim - inicio) < 0.5, "Deveria executar em menos de 500ms"