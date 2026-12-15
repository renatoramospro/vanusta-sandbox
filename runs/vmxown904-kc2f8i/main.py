import json

class Node:
    def __init__(self, value):
        self.value = value
        self.neighbors = []

def serialize(root):
    nodes = {}
    def collect(node):
        if id(node) not in nodes:
            nodes[id(node)] = node
            for neighbor in node.neighbors:
                collect(neighbor)
    collect(root)
    
    # Estrutura linear: {id: {"val": v, "adj": [ids]}}
    data = {nid: {"v": n.value, "a": [id(nb) for nb in n.neighbors]} for nid, n in nodes.items()}
    return json.dumps({"root": id(root), "nodes": data})

def deserialize(json_str):
    data = json.loads(json_str)
    nodes = {nid: Node(info["v"]) for nid, info in data["nodes"].items()}
    for nid, info in data["nodes"].items():
        nodes[nid].neighbors = [nodes[str(nb_id)] for nb_id in info["a"]]
    return nodes[str(data["root"])]

# Teste de Ciclo e Integridade
def test_graph():
    # Cria grafo: A -> B -> C -> A (ciclo)
    a, b, c = Node("A"), Node("B"), Node("C")
    a.neighbors = [b]
    b.neighbors = [c]
    c.neighbors = [a]
    
    serialized = serialize(a)
    reconstructed = deserialize(serialized)
    
    # Validação de identidade e ciclo
    assert reconstructed.value == "A"
    assert reconstructed.neighbors[0].neighbors[0].neighbors[0] is reconstructed
    print("Sucesso: Ciclo preservado e identidade mantida.")

if __name__ == "__main__":
    test_graph()