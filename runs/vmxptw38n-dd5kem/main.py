class AliasEngine:
    """
    Simulação de um resolvedor de alias.
    O erro comum é tratar atribuições como igualdades (Steensgaard) 
    em vez de inclusões (Andersen).
    """
    def __init__(self):
        self.points_to = {}

    def add_constraint(self, lhs, rhs):
        # Andersen: lhs = rhs -> points_to(rhs) ⊆ points_to(lhs)
        if lhs not in self.points_to: self.points_to[lhs] = set()
        if rhs not in self.points_to: self.points_to[rhs] = set()
        self.points_to[lhs].update(self.points_to[rhs])

    def points_to_set(self, var):
        return self.points_to.get(var, set())

# Experimento: Por que a ordem importa e por que o fluxo é crítico
def test_flow_insensitivity():
    engine = AliasEngine()
    # Cenário: p = &a; p = &b;
    # Se for flow-insensitive, p aponta para {a, b}
    engine.points_to['a'] = {'a'}
    engine.points_to['b'] = {'b'}
    
    # Atribuição 1
    engine.add_constraint('p', 'a')
    # Atribuição 2
    engine.add_constraint('p', 'b')
    
    result = engine.points_to_set('p')
    print(f"Resultado do Andersen (Flow-Insensitive): p -> {result}")
    
    # Contraexemplo: Em um programa real, se p = &a ocorre antes de p = &b,
    # em um ponto específico, p pode apontar apenas para 'a'.
    assert 'a' in result and 'b' in result
    print("Conclusão: O algoritmo padrão agrupa tudo, perdendo a precisão de fluxo.")

if __name__ == "__main__":
    test_flow_insensitivity()