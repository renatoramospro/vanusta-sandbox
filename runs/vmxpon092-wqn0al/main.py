class EscapeAnalyzer:
    def __init__(self, max_stack_size=64):
        self.objects = {}  # obj -> is_escaped
        self.sizes = {}    # obj -> size
        self.aliases = {}  # var -> obj
        self.fields = {}   # container -> [payloads]
        self.max_stack_size = max_stack_size

    def analyze(self, instructions):
        # 1. Coleta inicial e aplicação de guardas de tamanho
        for op, *args in instructions:
            if op == 'alloc':
                obj, size = args[0], args[1]
                self.objects[obj] = (size > self.max_stack_size)
                self.sizes[obj] = size
                self.fields[obj] = []
            elif op == 'assign':
                self.aliases[args[0]] = args[1]
            elif op == 'store_field':
                container, payload = args[0], args[1]
                if container in self.fields:
                    self.fields[container].append(payload)
                else:
                    # Tratamento conservador para container desconhecido
                    self.objects[payload] = True

        # 2. Ponto fixo para propagação de escape
        changed = True
        while changed:
            changed = False
            for op, *args in instructions:
                if op == 'call_external' or op == 'store_global':
                    obj = self.aliases.get(args[0], args[0])
                    if obj in self.objects and not self.objects[obj]:
                        self.objects[obj] = True
                        changed = True
                elif op == 'return':
                    obj = self.aliases.get(args[0], args[0])
                    if obj in self.objects and not self.objects[obj]:
                        self.objects[obj] = True
                        changed = True
                elif op == 'store_field':
                    container, payload = args[0], args[1]
                    # Se o container escapa, o payload escapa
                    if self.objects.get(container, False) and not self.objects.get(payload, True):
                        self.objects[payload] = True
                        changed = True
        return self.objects

# Testes de Integridade
analyzer = EscapeAnalyzer(max_stack_size=64)
instructions = [
    ('alloc', 'small_obj', 16),
    ('alloc', 'large_obj', 128),
    ('alloc', 'container', 32),
    ('store_field', 'container', 'small_obj'),
    ('store_global', 'container')
]

results = analyzer.analyze(instructions)
print(f"Status: {results}")

assert results['large_obj'] is True, "Objeto grande deve escapar"
assert results['container'] is True, "Store global deve escapar"
assert results['small_obj'] is True, "Propagação via store_field deve escapar"
print("Testes de integridade passados com sucesso.")