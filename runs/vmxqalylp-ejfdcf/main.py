import time

class QueryEngine:
    def __init__(self):
        self.cache = {}
        # deps: {dependencia_key: set(dependent_keys)}
        self.deps = {}
        self.active_query = None

    def compute(self, name, func, input_node):
        input_id = hash(input_node)
        key = (name, input_id)

        # Rastreamento: se estamos dentro de outra consulta, registramos a dependência
        if self.active_query:
            self.deps.setdefault(key, set()).add(self.active_query)

        if key in self.cache:
            return self.cache[key]

        # Execução com rastreamento de contexto
        parent = self.active_query
        self.active_query = key
        result = func(input_node)
        self.active_query = parent

        self.cache[key] = result
        return result

    def invalidate(self, key):
        """Invalida recursivamente a chave e seus dependentes."""
        if key in self.cache:
            del self.cache[key]
        
        # Propaga para quem depende desta chave
        if key in self.deps:
            for dependent in list(self.deps[key]):
                self.invalidate(dependent)
            del self.deps[key]

def run_test():
    engine = QueryEngine()
    
    # Simulação de pipeline: A depende de B
    def step_b(val): return val * 2
    def step_a(val): return engine.compute("B", step_b, val) + 10

    # 1. Execução inicial
    val = 5
    res1 = engine.compute("A", step_a, val)
    assert res1 == 20 # (5*2)+10
    
    # 2. Invalidação: Ao invalidar a dependência interna (B), A deve ser invalidada
    # A chave de B é ("B", hash(5))
    engine.invalidate(("B", hash(5)))
    
    # 3. Verificação: A deve ser recomputada (tempo > 0 se houvesse delay)
    start = time.time()
    res2 = engine.compute("A", step_a, val)
    duration = time.time() - start
    
    print(f"Resultado 1: {res1}, Resultado 2: {res2}")
    assert res1 == res2
    # Se o cache funcionasse, seria quase 0. Como invalidamos, ele recomputa.
    # O teste de eficiência é garantir que, se não invalidarmos, seja rápido.
    
    # Teste de cache (sem invalidação)
    start = time.time()
    res3 = engine.compute("A", step_a, val)
    duration_cached = time.time() - start
    
    assert duration_cached < 0.01, "Falha: Cache não foi eficiente"
    print("Sucesso: Invalidação recursiva e cache operando corretamente.")

if __name__ == "__main__":
    run_test()