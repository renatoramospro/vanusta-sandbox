class Node:
    def __init__(self, name, defs=None, uses=None):
        self.name = name
        self.defs = defs or set()  # Variáveis definidas aqui
        self.uses = uses or set()  # Variáveis usadas aqui
        self.preds = []
        self.reaching_defs = set() # Resultado da análise

def compute_reaching_defs(nodes):
    # Algoritmo de ponto fixo para Reaching Definitions
    changed = True
    while changed:
        changed = False
        for node in nodes:
            # IN[n] = União dos OUT[p] para todos os predecessores p
            in_set = set().union(*(p.reaching_defs for p in node.preds))
            
            # OUT[n] = GEN[n] U (IN[n] - KILL[n])
            # Aqui, GEN são as defs do nó, KILL são defs anteriores da mesma var
            new_out = node.defs.union({d for d in in_set if d[0] not in [n[0] for n in node.defs]})
            
            if new_out != node.reaching_defs:
                node.reaching_defs = new_out
                changed = True

# Cenário: x = 5 (n1) -> y = x + 1 (n2) -> x = 10 (n3) -> z = x (n4)
n1 = Node("n1", defs={("x", "n1")})
n2 = Node("n2", uses={"x"})
n3 = Node("n3", defs={("x", "n3")})
n4 = Node("n4", uses={"x"})

n2.preds = [n1]
n3.preds = [n2]
n4.preds = [n3]

compute_reaching_defs([n1, n2, n3, n4])

# Verificação: Em n4, a definição de x deve ser apenas n3
x_defs_at_n4 = [d for d in n4.reaching_defs if d[0] == "x"]
print(f"Definições de 'x' alcançando n4: {x_defs_at_n4}")
assert ("x", "n3") in x_defs_at_n4
assert ("x", "n1") not in x_defs_at_n4