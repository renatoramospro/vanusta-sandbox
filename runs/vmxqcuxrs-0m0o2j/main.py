class EscapeAnalyzer:
    """
    Motor de análise de escape baseado em fluxo.
    Um objeto escapa se:
    1. É retornado pela função.
    2. É atribuído a um escopo global.
    3. É passado para uma função que o armazena (sink).
    """
    def __init__(self):
        self.heap_allocations = 0
        self.stack_allocations = 0

    def analyze(self, function_name, local_vars, operations):
        # Regra: Se a operação for 'return' ou 'assign_global', o objeto escapa.
        escapes = any(op in ['return', 'assign_global', 'store_in_heap'] for op in operations)
        
        if escapes:
            self.heap_allocations += 1
            return "HEAP"
        else:
            self.stack_allocations += 1
            return "STACK"

# Teste de carga com casos de uso reais
analyzer = EscapeAnalyzer()
test_cases = [
    ("func_local", ["obj1"], ["local_mutation"]),      # Stack
    ("func_return", ["obj2"], ["return"]),             # Heap (escape por retorno)
    ("func_global", ["obj3"], ["assign_global"]),      # Heap (escape por global)
]

for name, locals, ops in test_cases:
    result = analyzer.analyze(name, locals, ops)
    print(f"Função {name}: {result}")

# Validação: 1 na stack (func_local), 2 na heap (func_return, func_global)
assert analyzer.stack_allocations == 1
assert analyzer.heap_allocations == 2
print(f"\nSucesso: {analyzer.stack_allocations} na stack, {analyzer.heap_allocations} na heap.")