class Access:
    def __init__(self, base, field=None):
        self.base = base
        self.field = field

def is_alias_insensitive(a1, a2):
    # Baseline: se o objeto base é o mesmo, assume-se alias (falso positivo)
    return a1.base == a2.base

def is_alias_sensitive(a1, a2):
    # Field-sensitive: se o objeto base é o mesmo, checa os campos
    if a1.base != a2.base:
        return False
    # Se ambos possuem campos e são diferentes, não há alias
    if a1.field and a2.field and a1.field != a2.field:
        return False
    return True

# Cenário: Acesso a campos distintos da mesma struct
access1 = Access("ptr_s", "campo_a")
access2 = Access("ptr_s", "campo_b")

# Teste
fp_insensitive = is_alias_insensitive(access1, access2)
fp_sensitive = is_alias_sensitive(access1, access2)

print(f"Baseline (Insensitive) detectou alias: {fp_insensitive}")
print(f"Motor (Sensitive) detectou alias: {fp_sensitive}")

# Validação do critério: Redução de falsos positivos
# No caso de campos distintos, o insensitive sempre gera um falso positivo.
# O sensitive retorna False (correto).
assert fp_insensitive == True
assert fp_sensitive == False
print("Sucesso: Falso positivo eliminado com sucesso.")