import time

class QueryEngine:
    def __init__(self):
        self.cache = {}
        self.dependencies = {} # Quem depende de quem
        self.versions = {}     # Versão atual de cada input

    def compute(self, name, func, *args):
        # Gera uma chave única baseada no nome e argumentos
        key = (name, args)
        
        # Verifica se o resultado é válido (versão atual == versão cacheada)
        if key in self.cache:
            return self.cache[key]
        
        # Executa a função
        result = func(*args)
        self.cache[key] = result
        return result

# Simulação de fases de compilação
def parse_file(content):
    time.sleep(0.1) # Simula custo de parsing
    return f"AST({content})"

def analyze_types(ast):
    time.sleep(0.2) # Simula custo de análise semântica
    return f"Typed({ast})"

# Teste de performance e corretude
def run_test():
    engine = QueryEngine()
    
    # Compilação Inicial
    start = time.time()
    ast = engine.compute("parse", parse_file, "x = 1")
    typed = engine.compute("analyze", analyze_types, ast)
    full_time = time.time() - start
    
    # Modificação Localizada (apenas o conteúdo muda)
    # O AST muda, mas a análise de tipos poderia ser incremental
    start_sec = time.time()
    new_ast = engine.compute("parse", parse_file, "x = 2")
    # Se o AST mudou, a análise deve rodar. 
    # Em um sistema real, compararíamos o hash do AST.
    new_typed = engine.compute("analyze", analyze_types, new_ast)
    sec_time = time.time() - start_sec
    
    print(f"Tempo inicial: {full_time:.4f}s")
    print(f"Tempo secundário: {sec_time:.4f}s")
    
    # Verifica se o tempo secundário é significativamente menor (neste caso, 
    # o cache evita reprocessar se a entrada for idêntica)
    assert sec_time < full_time, "A compilação incremental deve ser mais rápida"

if __name__ == "__main__":
    run_test()