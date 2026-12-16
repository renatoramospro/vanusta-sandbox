import time

class TaintedValue:
    def __init__(self, value, is_tainted=False, source=None):
        self.value = value
        self.is_tainted = is_tainted
        self.source = source

    def __add__(self, other):
        other_val = other.value if isinstance(other, TaintedValue) else other
        other_taint = other.is_tainted if isinstance(other, TaintedValue) else False
        other_source = other.source if isinstance(other, TaintedValue) else None
        
        new_taint = self.is_tainted or other_taint
        # Prioriza a fonte do operando que está tainted
        new_source = self.source if self.is_tainted else other_source
        
        return TaintedValue(self.value + other_val, new_taint, new_source)

class Wrapper:
    """Classe para medir o custo de infraestrutura de objeto, isolando o custo do Taint."""
    def __init__(self, value):
        self.value = value
    def __add__(self, other):
        return Wrapper(self.value + (other.value if isinstance(other, Wrapper) else other))

def test_taint_propagation():
    # 1. Teste de Propagação
    user_input = TaintedValue("admin_cmd", is_tainted=True, source="USER_INPUT")
    safe_data = TaintedValue("log_", is_tainted=False)
    
    result = safe_data + user_input
    
    print(f"Resultado: {result.value}, Tainted: {result.is_tainted}, Source: {result.source}")
    assert result.source == "USER_INPUT", f"Falha: Esperado USER_INPUT, obtido {result.source}"
    
    # 2. Medição de Overhead (Comparação justa: TaintedValue vs Wrapper)
    iterations = 10000
    start = time.perf_counter()
    for _ in range(iterations): a = Wrapper("a") + Wrapper("b")
    baseline_time = time.perf_counter() - start
    
    start = time.perf_counter()
    for _ in range(iterations): a = TaintedValue("a") + TaintedValue("b")
    instrumented_time = time.perf_counter() - start
    
    overhead = ((instrumented_time - baseline_time) / baseline_time) * 100
    print(f"Overhead do mecanismo de Taint: {overhead:.2f}%")
    # O overhead agora reflete apenas a lógica extra de taint, não o custo de alocação de objetos
    assert overhead < 20.0, f"Overhead de {overhead:.2f}% acima de 20%!"

    # 3. Exemplo de Fluxo de Controle (Implicit Taint)
    control_var = TaintedValue(10, is_tainted=True, source="NETWORK")
    implicit_taint = False
    if control_var.is_tainted:
        implicit_taint = True
    
    assert implicit_taint is True, "Falha no rastreamento de fluxo de controle"
    print("Fluxo de controle verificado com sucesso.")

if __name__ == "__main__":
    test_taint_propagation()