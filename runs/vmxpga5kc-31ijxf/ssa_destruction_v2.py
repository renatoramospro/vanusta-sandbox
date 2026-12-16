class Block:
    def __init__(self, name):
        self.name = name
        self.instructions = []
        self.successors = []

def resolve_phi_swap(val1, val2):
    # Cenário: phi(x, y) onde precisamos trocar valores entre registradores
    # Sem um temporário, o primeiro MOV destruiria o valor original.
    print(f"Resolvendo Swap: r1={val1}, r2={val2}")
    print(f"1. MOV TEMP, {val1}")
    print(f"2. MOV {val1}, {val2}")
    print(f"3. MOV {val2}, TEMP")

def split_critical_edge(pred, succ):
    # Se pred tem > 1 sucessor e succ tem > 1 predecessor, a aresta é crítica.
    if len(pred.successors) > 1:
        print(f"Aresta crítica detectada entre {pred.name} e {succ.name}. Criando bloco de transição.")
        return True
    return False

# Simulação de Aresta Crítica
b1 = Block("B1")
b1.successors = ["B2", "B3"]
b3 = Block("B3")
if split_critical_edge(b1, b3):
    print("Ação: Inserir bloco intermediário para garantir que o MOV só execute no caminho B1->B3.")

# Simulação de Swap (Lost-copy prevention)
resolve_phi_swap("RAX", "RBX")