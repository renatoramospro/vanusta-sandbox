class RIG:
    def __init__(self, nodes):
        self.adj = {node: set() for node in nodes}
    
    def add_interference(self, u, v):
        if u != v:
            self.adj[u].add(v)
            self.adj[v].add(u)

    def simplify(self, k):
        stack = []
        graph = {n: set(neighbors) for n, neighbors in self.adj.items()}
        
        while graph:
            # Heurística: encontrar nó com grau < k
            nodes_to_remove = [n for n in graph if len(graph[n]) < k]
            
            if not nodes_to_remove:
                # Spill: escolhe o nó com maior grau (heurística simples)
                node = max(graph, key=lambda n: len(graph[n]))
                print(f"Spill potencial: {node}")
            else:
                node = nodes_to_remove[0]
            
            stack.append(node)
            # Remove do grafo e atualiza adjacências
            for neighbor in graph[node]:
                graph[neighbor].remove(node)
            del graph[node]
        return stack

# Teste: 5 variáveis, K=2 (arquitetura restrita)
rig = RIG(['a', 'b', 'c', 'd', 'e'])
rig.add_interference('a', 'b')
rig.add_interference('b', 'c')
rig.add_interference('c', 'd')
rig.add_interference('d', 'e')
rig.add_interference('e', 'a')

stack = rig.simplify(k=2)
print(f"Ordem de simplificação: {stack}")