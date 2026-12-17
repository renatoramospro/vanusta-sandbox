import time

class AliasAnalysis:
    def __init__(self):
        self.parent = {}

    def find(self, i):
        if self.parent.get(i, i) == i:
            return i
        self.parent[i] = self.find(self.parent[i])
        return self.parent[i]

    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            self.parent[root_i] = root_j

    def may_alias(self, p1, p2):
        return self.find(p1) == self.find(p2)

def calculate_cost(alias_engine, instructions):
    # Custo: Acesso a alias = 2 ciclos, acesso direto = 1 ciclo
    total_cost = 0
    for instr in instructions:
        if instr['type'] == 'load':
            if alias_engine.may_alias(instr['ptr1'], instr['ptr2']):
                total_cost += 2
            else:
                total_cost += 1
    return total_cost

# Simulação de carga de trabalho
engine = AliasAnalysis()
# Instruções: p1 aponta para A, p2 aponta para A (conflito)
engine.union('p1', 'A')
engine.union('p2', 'A')

instructions = [{'type': 'load', 'ptr1': 'p1', 'ptr2': 'p2'}]

start = time.perf_counter()
cost = calculate_cost(engine, instructions)
end = time.perf_counter()

print(f"Custo calculado: {cost} ciclos")
print(f"Tempo de análise: {end - start:.8f}s")