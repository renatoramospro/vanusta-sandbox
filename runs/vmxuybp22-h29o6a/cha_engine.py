class ClassNode:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.methods = set()

def get_all_subclasses(root, all_classes):
    return [c for c in all_classes if c.parent == root]

def is_monomorphic(target_class, method_name, all_classes):
    """
    CHA: Verifica se o método é sobrescrito em qualquer subclasse.
    """
    implementations = []
    
    def search(cls):
        if method_name in cls.methods:
            implementations.append(cls.name)
        for sub in get_all_subclasses(cls, all_classes):
            search(sub)
            
    search(target_class)
    return len(implementations) == 1

# Setup da hierarquia
base = ClassNode("Base")
base.methods.add("draw")

child1 = ClassNode("Child1", parent=base)
child2 = ClassNode("Child2", parent=base)
child2.methods.add("draw") # Sobrescrita!

all_classes = [base, child1, child2]

# Teste
print(f"Chamada em Base.draw monomórfica? {is_monomorphic(base, 'draw', all_classes)}")
print(f"Chamada em Child1.draw monomórfica? {is_monomorphic(child1, 'draw', all_classes)}")