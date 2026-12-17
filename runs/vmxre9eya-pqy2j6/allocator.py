import collections

class RegisterAllocator:
    def __init__(self, k):
        self.k = k
        self.adj = collections.defaultdict(set)
        self.spill_costs = collections.defaultdict(int)
        self.moves = set() # (src, dst)

    def add_interference(self, u, v):
        if u != v:
            self.adj[u].add(v)
            self.adj[v].add(u)

    def calculate_spill_cost(self, var, uses, depth):
        # Heurística: custo = soma(10^depth)
        self.spill_costs[var] = sum(10**d for d in uses.get(var, []))

    def simplify_and_color(self):
        stack = []
        graph = {n: set(neighbors) for n, neighbors in self.adj.items()}
        
        # Fase de Simplificação
        while graph:
            # Prioriza nós com grau < K (não-spill)
            nodes = sorted(graph.keys(), key=lambda n: len(graph[n]))
            node = nodes[0]
            
            if len(graph[node]) >= self.k:
                # Heurística de Spill: menor custo / grau
                node = min(graph.keys(), key=lambda n: self.spill_costs[n] / (len(graph[n]) + 1))
            
            stack.append(node)
            for neighbor in graph[node]:
                graph[neighbor].remove(node)
            del graph[node]
            
        # Fase de Coloração (Select)
        colors = {}
        while stack:
            node = stack.pop()
            used_colors = {colors[n] for n in self.adj[node] if n in colors}
            for c in range(self.k):
                if c not in used_colors:
                    colors[node] = c
                    break
            else:
                colors[node] = "SPILL"
        return colors

# Teste de Corretude
alloc = RegisterAllocator(k=3)
# Simulação de interferência: 5 variáveis vivas simultâneas
vars = ['v1', 'v2', 'v3', 'v4', 'v5']
for i in range(len(vars)):
    for j in range(i + 1, len(vars)):
        alloc.add_interference(vars[i], vars[j])
        alloc.calculate_spill_cost(vars[i], {vars[i]: [1]}, 1)

result = alloc.simplify_and_color()
print(f"Alocação: {result}")
assert result['v1'] != result['v2'], "Colisão detectada!"
print("Teste de corretude: SUCESSO")