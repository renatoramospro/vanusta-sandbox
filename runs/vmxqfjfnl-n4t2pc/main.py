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
        
        # Lógica de propagação: se um dos lados é tainted, o resultado é tainted.
        # A fonte é preservada do operando que a possui.
        new_taint = self.is_tainted or other_taint
        new_source = self.source if self.is_tainted else other_source
        
        return TaintedValue(self.value + other_val, new_taint, new_source)

class Sink:
    @staticmethod
    def execute(data):
        if data.is_tainted:
            print(f"ALERTA: Sumidouro atingido por dado vindo de {data.source}!")
        return data.value

def test_taint_propagation():
    # 1. Teste de Propagação (Correção do Bug)
    user_input = TaintedValue("admin_cmd", is_tainted=True, source="USER_INPUT")
    safe_data = TaintedValue("log_", is_tainted=False)
    
    result = safe_data + user_input
    
    print(f"Resultado: {result}")
    assert result.source == "USER_INPUT", f"Esperado USER_INPUT, obtido {result.source}"
    
    # 2. Medição de Overhead
    iterations = 100000
    start = time.perf_counter()
    for _ in range(iterations): a = "a" + "b"
    native_time = time.perf_counter() - start
    
    start = time.perf_counter()
    for _ in range(iterations): a = TaintedValue("a") + TaintedValue("b")
    instrumented_time = time.perf_counter() - start
    
    overhead = (instrumented_time / native_time) - 1
    print(f"Overhead de execução: {overhead:.2%}")
    assert overhead < 20.0, "Overhead acima de 20%!"

if __name__ == "__main__":
    test_taint_propagation()