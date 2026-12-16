path=escape_analyzer.py
class ObjectNode:
    def __init__(self, name):
        self.name = name
        self.escaped = False

def analyze_escape(instructions):
    """
    Simula a análise de escape.
    Instruções: ('alloc', obj), ('store_global', obj), ('return', obj)
    """
    objects = {}
    for op, obj in instructions:
        if op == 'alloc':
            objects[obj] = ObjectNode(obj)
        elif op == 'store_global':
            if obj in objects:
                objects[obj].escaped = True
    return objects

# Cenário 1: Objeto local (não escapa)
# Cenário 2: Objeto armazenado em global (escapa)
test_cases = [
    [('alloc', 'obj1'), ('return', 'obj1')],
    [('alloc', 'obj2'), ('store_global', 'obj2')]
]

for i, ops in enumerate(test_cases):
    results = analyze_escape(ops)
    for name, node in results.items():
        print(f"Cenário {i+1}: Objeto {name} escapou? {node.escaped}")
        # Validação: Se foi armazenado em global, DEVE ter escapado
        if i == 1:
            assert node.escaped is True, "Falha: Objeto global deveria ter escapado"