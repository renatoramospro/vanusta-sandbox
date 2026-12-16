class TaintedValue:
    def __init__(self, value, is_tainted=False, source=None):
        self.value = value
        self.is_tainted = is_tainted
        self.source = source

    def __add__(self, other):
        other_val = other.value if isinstance(other, TaintedValue) else other
        new_taint = self.is_tainted or (isinstance(other, TaintedValue) and other.is_tainted)
        return TaintedValue(self.value + other_val, new_taint, self.source)

    def __repr__(self):
        return f"Value({self.value}, tainted={self.is_tainted}, source={self.source})"

# Simulação do Motor
def test_taint_propagation():
    # Fonte: Entrada do usuário
    user_input = TaintedValue("admin_cmd", is_tainted=True, source="USER_INPUT")
    
    # Processamento seguro
    safe_data = TaintedValue("log_", is_tainted=False)
    
    # Propagação: O dado contaminado contamina o resultado da operação
    result = safe_data + user_input
    
    print(f"Resultado: {result}")
    
    # Verificação de Sumidouro
    if result.is_tainted:
        print(f"ALERTA: Sumidouro atingido por dado vindo de {result.source}!")
    
    assert result.is_tainted == True
    assert result.source == "USER_INPUT"

if __name__ == "__main__":
    test_taint_propagation()