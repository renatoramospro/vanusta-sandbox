class TypeNode:
    def __init__(self, name, is_universal=False):
        self.name = name
        self.is_universal = is_universal

def may_alias(type_a, type_b):
    # Regra 1: Se um dos tipos é universal (char*, void*), ele faz alias com tudo
    if type_a.is_universal or type_b.is_universal:
        return True
    # Regra 2: Tipos distintos não fazem alias (Strict Aliasing)
    return type_a.name == type_b.name

# Setup de tipos
t_int = TypeNode("int")
t_float = TypeNode("float")
t_char = TypeNode("char", is_universal=True)

# Validação
tests = [
    (t_int, t_float, False), # Strict Aliasing: int != float
    (t_int, t_char, True),   # char* é universal
    (t_char, t_float, True)  # char* é universal
]

for t1, t2, expected in tests:
    result = may_alias(t1, t2)
    print(f"Alias({t1.name}, {t2.name}) = {result} | Esperado: {expected}")
    assert result == expected

# Simulação de Custo
def calculate_redundant_loads(access_sequence):
    """Simula o custo de memória baseado em TBAA."""
    loads = 0
    cache = {} # Armazena o último valor conhecido por tipo
    for ptr_type, val in access_sequence:
        # Se o tipo é universal, invalidamos o cache (conservadorismo)
        if ptr_type.is_universal:
            cache = {}
            loads += 1
        elif ptr_type not in cache:
            cache[ptr_type] = val
            loads += 1
    return loads

# Cenário: Sequência de acessos
# 1. int, 2. int (redundante), 3. char (invalida), 4. int (reload)
seq = [(t_int, 10), (t_int, 10), (t_char, 5), (t_int, 10)]
print(f"Total de loads: {calculate_redundant_loads(seq)}")