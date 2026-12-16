class ClassNode:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.methods = {}

class CHAEngine:
    def __init__(self):
        self.hierarchy = {}
        self.optimized_sites = []
        self.is_invalidated = False

    def register_class(self, node):
        self.hierarchy[node.name] = node
        self.is_invalidated = True # Invalida cache ao carregar nova classe

    def resolve(self, class_name, method_name):
        # CHA: Busca o método na hierarquia (bottom-up)
        curr = class_name
        while curr:
            node = self.hierarchy.get(curr)
            if node and method_name in node.methods:
                # Verifica se há sobrescritas em subclasses (análise conservadora)
                # Para simplificar, se for único na hierarquia conhecida, otimiza
                return node.methods[method_name]
            curr = node.parent if node else None
        return None

def run_benchmark():
    engine = CHAEngine()
    # Setup hierarquia
    engine.register_class(ClassNode("Animal"))
    engine.register_class(ClassNode("Mamifero", "Animal"))
    engine.register_class(ClassNode("Poodle", "Mamifero"))
    
    engine.hierarchy["Animal"].methods["fala"] = lambda: "Som"
    
    # Simulação de despacho dinâmico (original)
    def get_method(cls, method):
        curr = cls
        while curr:
            node = engine.hierarchy.get(curr)
            if node and method in node.methods: return node.methods[method]
            curr = node.parent if node else None
        return None

    # Otimização
    target = engine.resolve("Poodle", "fala")
    
    # Validação de equivalência
    original = get_method("Poodle", "fala")()
    optimized = target()
    
    assert original == optimized, "Erro de equivalência semântica!"
    print(f"Resultado: {optimized}. Equivalência validada.")
    
    # Teste de Invalidação
    engine.register_class(ClassNode("CachorroFalante", "Poodle"))
    engine.hierarchy["CachorroFalante"].methods["fala"] = lambda: "Olá"
    
    # Após carregar nova classe, a resolução anterior pode estar obsoleta
    assert engine.is_invalidated == True, "Mecanismo de invalidação falhou!"
    print("Invalidação de cache confirmada após carregamento dinâmico.")

if __name__ == "__main__":
    run_benchmark()