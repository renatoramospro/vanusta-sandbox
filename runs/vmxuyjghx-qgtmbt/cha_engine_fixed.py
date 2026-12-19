class ClassNode:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.declared_methods = set()

def get_implementation(cls, method_name, all_classes):
    """Retorna o nome da classe que fornece a implementação efetiva do método."""
    if method_name in cls.declared_methods:
        return cls.name
    if cls.parent:
        return get_implementation(cls.parent, method_name, all_classes)
    return None

def get_all_subclasses(root, all_classes):
    return [c for c in all_classes if c.parent == root]

def is_monomorphic(target_class, method_name, all_classes):
    """
    CHA Corrigida: Verifica se todas as subclasses de target_class 
    resolvem o método para a mesma implementação.
    """
    # 1. Identifica a implementação base para o tipo alvo
    base_impl = get_implementation(target_class, method_name, all_classes)
    if base_impl is None:
        return False

    # 2. Verifica se alguma subclasse sobrescreve o método
    def check_subclasses(cls):
        for sub in get_all_subclasses(cls, all_classes):
            # Se a subclasse declara o método, ela sobrescreveu
            if method_name in sub.declared_methods:
                return False
            # Se não, continua descendo
            if not check_subclasses(sub):
                return False
        return True

    return check_subclasses(target_class)

# Setup: Base -> Child1 (herda), Child2 (sobrescreve)
base = ClassNode("Base")
base.declared_methods.add("draw")

child1 = ClassNode("Child1", parent=base)
child2 = ClassNode("Child2", parent=base)
child2.declared_methods.add("draw")

all_classes = [base, child1, child2]

# Testes
# 1. Chamada em Child1: Polimórfica (pois Child2 sobrescreve o método da Base)
print(f"Chamada em Child1.draw monomórfica? {is_monomorphic(child1, 'draw', all_classes)}")
# 2. Chamada em Base: Polimórfica (pois existem duas implementações: Base e Child2)
print(f"Chamada em Base.draw monomórfica? {is_monomorphic(base, 'draw', all_classes)}")

# 3. Caso Monomórfico
child3 = ClassNode("Child3", parent=child1)
all_classes.append(child3)
print(f"Chamada em Child3.draw monomórfica? {is_monomorphic(child3, 'draw', all_classes)}")