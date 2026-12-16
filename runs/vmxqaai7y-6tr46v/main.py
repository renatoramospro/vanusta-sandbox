import time

class DependencyTracker:
    stack = []

class QueryEngine:
    def __init__(self):
        self.cache = {}
        self.deps = {}  # {input_id: set(dependent_queries)}
        self.results = {}

    def compute(self, name, func, input_node):
        input_id = hash(input_node)
        key = (name, input_id)

        # Rastreamento: se estamos dentro de outra consulta, registramos a dependência
        if DependencyTracker.stack:
            parent_key = DependencyTracker.stack[-1]
            self.deps.setdefault(input_id, set()).add(parent_key)

        if key in self.results:
            return self.results[key]

        # Execução com rastreamento
        DependencyTracker.stack.append(key)
        result = func(input_node)
        DependencyTracker.stack.pop()

        self.results[key] = result
        return result

    def invalidate(self, input_id):
        # Propagação de invalidação para dependentes
        if input_id in self.deps:
            for dep_key in list(self.deps[input_id]):
                if dep_key in self.results:
                    del self.results[dep_key]
            del self.deps[input_id]

# Simulação de fases
def parse(code):
    return hash(code.split("//")[0].strip())

def analyze(input_node):
    time.sleep(0.05)
    return f"Analyzed({input_node})"

def run_test():
    engine = QueryEngine()
    
    # 1. Consulta Aninhada
    def full_pipeline(code):
        ast = parse(code)
        return engine.compute("analyze", analyze, ast)

    # Execução inicial
    code = "x = 1 // A"
    res1 = full_pipeline(code)
    
    # 2. Modificação semântica nula
    code_new = "x = 1 // B"
    res2 = full_pipeline(code_new)
    
    # 3. Modificação semântica real (invalidação necessária)
    code_real = "x = 2 // A"
    ast_real = parse(code_real)
    engine.invalidate(hash("x = 1")) # Invalida o AST antigo
    
    start = time.time()
    res3 = engine.compute("analyze", analyze, ast_real)
    duration = time.time() - start
    
    print(f"Resultado 1: {res1}, Resultado 2: {res2}")
    assert res1 == res2, "Falha: Cache não funcionou para mudanças semânticas nulas"
    assert duration < 0.01, "Falha: Invalidação não foi eficiente"
    print("Sucesso: Grafo de dependências e invalidação operando corretamente.")

if __name__ == "__main__":
    run_test()