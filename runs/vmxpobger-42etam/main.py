class EscapeAnalyzer:
    def __init__(self, max_stack_size=64):
        self.objects = {}  # obj -> is_escaped
        self.aliases = {}  # var -> obj
        self.fields = {}   # container -> [payloads]
        self.max_stack_size = max_stack_size

    def _mark_escape(self, obj):
        if obj in self.objects and not self.objects[obj]:
            self.objects[obj] = True
            # Propagação transitiva: se o container escapa, o conteúdo também
            for container, payloads in self.fields.items():
                if obj in payloads and self.objects.get(container, False):
                    self._mark_escape(container)

    def analyze(self, instructions):
        # 1. Passada de coleta de aliases e campos
        for op, *args in instructions:
            if op == 'alloc':
                obj, size = args[0], args[1]
                self.objects[obj] = False
                self.fields[obj] = []
            elif op == 'assign':
                self.aliases[args[0]] = args[1]
            elif op == 'store_field':
                self.fields[args[0]].append(args[1])

        # 2. Ponto fixo para propagação de escape
        changed = True
        while changed:
            changed = False
            for op, *args in instructions:
                if op == 'call_external':
                    if not self.objects.get(args[0], True):
                        self.objects[args[0]] = True
                        changed = True
                elif op == 'return':
                    obj = self.aliases.get(args[0], args[0])
                    if not self.objects.get(obj, True):
                        self.objects[obj] = True
                        changed = True
                elif op == 'store_field':
                    container, payload = args[0], args[1]
                    if self.objects.get(container, False) and not self.objects.get(payload, True):
                        self.objects[payload] = True
                        changed = True
        return self.objects

# Testes de Integridade
analyzer = EscapeAnalyzer()
instructions = [
    ('alloc', 'req', 16),
    ('call_external', 'req'),
    ('alloc', 'buf', 16),
    ('alloc', 'box', 32),
    ('store_field', 'box', 'buf'),
    ('assign', 'alias_buf', 'buf'),
    ('return', 'alias_buf')
]

results = analyzer.analyze(instructions)
print(f"Status: {results}")

assert results['req'] is True, "Cenário 1: Call externo deve escapar"
assert results['buf'] is True, "Cenário 2/3: Propagação via store_field e alias deve escapar"
print("Testes de integridade passados com sucesso.")