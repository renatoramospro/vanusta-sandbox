class Node:
    def __init__(self, val):
        self.val = val
        self.next = None

def analyze_access_cost(structure_type):
    """
    Simula a predição de custo baseada na forma.
    Em uma lista, o custo é O(N). Em um array, O(1).
    """
    costs = {
        "linear_list": "O(N) - Cache Misses sequenciais",
        "tree": "O(log N) - Cache Misses por nível",
        "cyclic": "O(N) - Risco de loop infinito/cache thrashing"
    }
    return costs.get(structure_type, "Desconhecido")

# Cenário: O compilador vê um ponteiro 'p'
# Alias Analysis diria apenas: "p aponta para Heap"
# Shape Analysis infere: "p é o head de uma lista"

print(f"Custo inferido para Lista: {analyze_access_cost('linear_list')}")
print(f"Custo inferido para Árvore: {analyze_access_cost('tree')}")

# Contraexemplo: O erro de assumir que toda estrutura é linear
def check_alias_assumption():
    # Se assumirmos que é linear, mas for um ciclo, o custo de prefetch falha
    structure = "cyclic"
    predicted = "linear_list"
    
    if predicted != structure:
        print(f"ERRO: A suposição de estrutura linear falhou para {structure}. Custo real: {analyze_access_cost(structure)}")

check_alias_assumption()