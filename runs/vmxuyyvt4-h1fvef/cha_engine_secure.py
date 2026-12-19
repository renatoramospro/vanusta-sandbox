class ClassNode:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        # Armazena {nome_metodo: assinatura_tupla}
        self.methods = {}

    def add_method(self, name, signature):
        self.methods[name] = signature

def get_implementation(cls, method_name):
    if method_name in cls.methods:
        return cls, cls.methods[method_name]
    if cls.parent:
        return get_implementation(cls.parent, method_name)
    return None, None

def is_monomorphic(target_class, method_name, all_classes):
    # Validação de entrada
    if not isinstance(target_class, ClassNode) or not isinstance(method_name, str):
        raise ValueError("Entrada inválida para análise de CHA")

    # 1. Resolve a implementação base para o receptor (tipo estático)
    base_cls, base_sig = get_implementation(target_class, method_name)
    if base_cls is None:
        return False

    # 2. Verifica subclasses para garantir que nenhuma sobrescreve com assinatura incompatível
    # ou introduz uma nova implementação.
    def check_hierarchy(cls):
        for sub in [c for c in all_classes if c.parent == cls]:
            if method_name in sub.methods:
                # Se a subclasse declara o método, deve ter a mesma assinatura para ser monomórfica
                # Se a assinatura for diferente, é uma sobrecarga ou erro de tipo, logo, polimórfico.
                if sub.methods[method_name] != base_sig:
                    return False
                # Se a assinatura é igual, é uma re-declaração (sobrescrita), 
                # o que torna o despacho dinâmico para essa subclasse.
                return False
            if not check_hierarchy(sub):
                return False
        return True

    return check_hierarchy(target_class)

# Teste de Validação
base = ClassNode("Base")
base.add_method("draw", ("int",))

child1 = ClassNode("Child1", parent=base)
child2 = ClassNode("Child2", parent=base)
child2.add_method("draw", ("int",)) # Sobrescrita real

all_classes = [base, child1, child2]

# Child1 não sobrescreve, logo, para um receptor do tipo Child1, 
# a única implementação possível é a da Base.
print(f"Child1.draw monomórfica? {is_monomorphic(child1, 'draw', all_classes)}")
# Base.draw é polimórfica pois Child2 sobrescreve
print(f"Base.draw monomórfica? {is_monomorphic(base, 'draw', all_classes)}")