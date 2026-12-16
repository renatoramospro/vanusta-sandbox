class EscapeAnalyzer:
    """
    Motor de análise estática simplificado.
    Regra: Se o objeto é referenciado fora do escopo local, ele escapa.
    """
    def __init__(self):
        self.heap_allocations = 0
        self.stack_allocations = 0

    def analyze(self, function_name, local_refs, global_refs):
        # Se uma referência local é atribuída a um global, há escape.
        escapes = any(ref in global_refs for ref in local_refs)
        
        if escapes:
            self.heap_allocations += 1
            return "HEAP"
        else:
            self.stack_allocations += 1
            return "STACK"

# Teste de carga
analyzer = EscapeAnalyzer()
# Cenário: Objeto local (stack_eligible) vs Objeto retornado/global (heap_required)
test_cases = [
    ("func1", ["local_obj"], []),              # Stack
    ("func2", ["local_obj"], ["global_list"]), # Heap (escape)
]

for name, locals, globals in test_cases:
    result = analyzer.analyze(name, locals, globals)
    print(f"Função {name}: {result}")

assert analyzer.stack_allocations == 1
assert analyzer.heap_allocations == 1
print(f"\nResultado: {analyzer.stack_allocations} na stack, {analyzer.heap_allocations} na heap.")