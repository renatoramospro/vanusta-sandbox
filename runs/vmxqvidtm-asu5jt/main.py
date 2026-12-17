class MemoryAccess:
    def __init__(self, base, offset, size):
        self.base = base
        self.offset = offset
        self.size = size

    def range(self):
        return (self.base + self.offset, self.base + self.offset + self.size)

def check_alias(access1, access2):
    """
    Motor de Disambiguação: Retorna True se houver possibilidade de alias.
    """
    # Equívoco comum: checar apenas a base.
    # Correção: checar intersecção de intervalos [start, end).
    r1 = access1.range()
    r2 = access2.range()
    
    # Intersecção: max(start1, start2) < min(end1, end2)
    return max(r1[0], r2[0]) < min(r1[1], r2[1])

# Cenário: Dois ponteiros apontando para o mesmo buffer, mas offsets diferentes.
# Análise estática ingênua diria que há dependência (mesma base).
# Nosso motor identifica que não há sobreposição.
load = MemoryAccess(base=0x1000, offset=0, size=4)
store = MemoryAccess(base=0x1000, offset=8, size=4)

alias = check_alias(load, store)
print(f"Alias detectado: {alias}")
assert alias == False, "O motor falhou em disambiguar endereços não sobrepostos!"