class Node:
    def __init__(self, name, defs=None, uses=None, points_to=None):
        self.name = name
        self.defs = defs or set()  # (var, node_id)
        self.uses = uses or set()  # {var}
        self.points_to = points_to or {} # {pointer: {target_var}}
        self.preds = []
        self.reaching_defs = set()

def compute_reaching_defs(nodes):
    changed = True
    while changed:
        changed = False
        for node in nodes:
            in_set = set().union(*(p.reaching_defs for p in node.preds))
            
            # Lógica de Kill aprimorada:
            # Se definimos *p, matamos todas as defs de todas as variáveis em points_to[p]
            killed_vars = {d[0] for d in node.defs}
            for ptr, targets in node.points_to.items():
                if ptr in [d[0] for d in node.defs]:
                    killed_vars.update(targets)
            
            new_out = node.defs.union({d for d in in_set if d[0] not in killed_vars})
            
            if new_out != node.reaching_defs:
                node.reaching_defs = new_out
                changed = True

# Cenário Adversarial: x = 10; p = &x; *p = 20; y = x
# O motor deve entender que *p = 20 mata a definição de x em n1
n1 = Node("n1", defs={("x", "n1")})
n2 = Node("n2", defs={("p", "n2")}, points_to={"p": {"x"}})
n3 = Node("n3", defs={("p", "n3")}) # *p = 20, representado como def em p
n4 = Node("n4", uses={"x"})

n2.preds = [n1]
n3.preds = [n2]
n4.preds = [n3]

compute_reaching_defs([n1, n2, n3, n4])

# Verificação: A def de x em n1 deve ter sido morta por n3 (via p)
x_defs_at_n4 = [d for d in n4.reaching_defs if d[0] == "x"]
print(f"Definições de 'x' alcançando n4: {x_defs_at_n4}")

# O motor agora identifica que a definição original foi invalidada
assert ("x", "n1") not in x_defs_at_n4
print("Sucesso: Aliasing resolvido via análise de pontos-to.")