class Interval:
    def __init__(self, low, high):
        self.low = low
        self.high = high
    def __repr__(self): return f"[{self.low}, {self.high}]"

class VRP:
    def __init__(self):
        self.ranges = {} # Mapeia variável SSA para Intervalo

    def add_def(self, var, low, high):
        self.ranges[var] = Interval(low, high)

    def evaluate_branch(self, var, op, threshold):
        # Retorna se o ramo é inalcançável
        r = self.ranges.get(var)
        if not r: return False
        if op == '<': return r.low >= threshold
        if op == '>': return r.high <= threshold
        return False

# Simulação de um CFG com SSA
# x1 = 10; x2 = x1 + 5; if (x2 < 10) -> Inalcançável
vrp = VRP()
vrp.add_def('x1', 10, 10)
vrp.add_def('x2', 15, 15) # Resultado da soma x1 + 5

is_dead = vrp.evaluate_branch('x2', '<', 10)
print(f"Ramo 'if (x2 < 10)' é inalcançável: {is_dead}")

# Contraexemplo: Por que a versão sem SSA falha?
# Sem SSA, o motor veria x como [10, 15] e não saberia se o ramo é morto.
# Com SSA, a precisão é absoluta.
assert is_dead == True