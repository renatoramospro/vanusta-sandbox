class EscapeAnalyzer:
    def __init__(self):
        # Mapeia objeto -> status de escape
        self.objects = {}

    def analyze(self, instructions):
        for op, obj, *args in instructions:
            if op == 'alloc':
                self.objects[obj] = False
            elif op == 'store_global' or op == 'return':
                # Se for retornado ou global, escapa do escopo atual
                if obj in self.objects:
                    self.objects[obj] = True
            elif op == 'store_field':
                # Se um objeto é armazenado em outro, ele herda o status de escape do destino
                target = args[0]
                if self.objects.get(target, True): # Se o destino escapa, o objeto também
                    self.objects[obj] = True
        return self.objects

# Testes de integridade
analyzer = EscapeAnalyzer()
# Cenário: obj1 é retornado (escapa), obj2 é local (não escapa)
instructions = [
    ('alloc', 'obj1'),
    ('alloc', 'obj2'),
    ('return', 'obj1')
]

results = analyzer.analyze(instructions)

print(f"Status: {results}")
assert results['obj1'] is True, "Falha: Objeto retornado deve ser marcado como escape"
assert results['obj2'] is False, "Falha: Objeto local não deve ser marcado como escape"
print("Teste de integridade passado com sucesso.")