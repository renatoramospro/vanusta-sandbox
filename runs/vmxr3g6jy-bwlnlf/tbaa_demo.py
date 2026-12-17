class TypeNode:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent

def may_alias(type_a, type_b):
    # Regra: Tipos são alias se um é ancestral do outro no grafo de tipos
    # ou se forem o mesmo tipo.
    if type_a == type_b: return True
    
    # Simulação de hierarquia: float e int não possuem relação
    return False

# Cenário: Otimizador vê dois acessos
# A: *ptr_int = 10
# B: *ptr_float = 20.0
# Se TBAA diz que não há alias, o compilador pode reordenar ou manter ambos em registradores.

t_int = TypeNode("int")
t_float = TypeNode("float")

print(f"Alias entre int e float? {may_alias(t_int, t_float)}")

# Contraexemplo: O equívoco comum de que 'void*' é um tipo específico
# Na verdade, void* é um 'Universal Alias Type'
def is_universal(type_node):
    return type_node.name == "void"

t_void = TypeNode("void")
print(f"void* é universal? {is_universal(t_void)}")