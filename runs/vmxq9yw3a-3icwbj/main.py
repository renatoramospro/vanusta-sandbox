import time
import hashlib

class ASTNode:
    def __init__(self, content, semantic_id):
        self.content = content
        self.semantic_id = semantic_id # O que realmente importa para o compilador

    def __hash__(self):
        return hash(self.semantic_id)

    def __eq__(self, other):
        return self.semantic_id == other.semantic_id

class QueryEngine:
    def __init__(self):
        self.cache = {}
        self.deps = {} # {node_id: set(dependents)}
        self.results = {}

    def compute(self, name, func, input_node):
        key = (name, hash(input_node))
        
        if key in self.results:
            return self.results[key]
        
        # Executa e registra dependência
        result = func(input_node)
        self.results[key] = result
        return result

# Simulação de fases
def parse(code):
    # Simula que comentários não mudam o semantic_id
    semantic_id = code.split("//")[0].strip()
    return ASTNode(code, semantic_id)

def analyze_types(ast):
    time.sleep(0.1) # Custo real da análise
    return f"Typed({ast.semantic_id})"

def run_test():
    engine = QueryEngine()
    
    # 1. Compilação Inicial
    code1 = "x = 1 // comentário A"
    ast1 = parse(code1)
    
    start_full = time.time()
    res1 = engine.compute("analyze", analyze_types, ast1)
    time_full = time.time() - start_full
    
    # 2. Modificação semântica nula (apenas comentário muda)
    code2 = "x = 1 // comentário B"
    ast2 = parse(code2)
    
    start_sec = time.time()
    res2 = engine.compute("analyze", analyze_types, ast2)
    time_sec = time.time() - start_sec
    
    print(f"Tempo inicial: {time_full:.4f}s")
    print(f"Tempo secundário (semântica igual): {time_sec:.4f}s")
    
    # Validação: tempo secundário deve ser quase zero (cache hit)
    assert time_sec < (time_full * 0.05), "Falha: Análise secundária não foi < 5% do tempo inicial"
    print("Sucesso: O sistema ignorou a mudança irrelevante.")

if __name__ == "__main__":
    run_test()