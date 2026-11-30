# Simulação de Síntese NL -> Código (Implementação Funcional em Python)
def synthesize_functional_filter_map(numbers):
    # A síntese deve resultar em código que usa filter e map
    even_numbers = filter(lambda x: x % 2 == 0, numbers)
    doubled_evens = map(lambda x: x * 2, even_numbers)
    return list(doubled_evens)

# Testes rigorosos (Unitários, Integração, Edge Cases)
def run_test(input_list, expected_output):
    try:
        actual_output = synthesize_functional_filter_map(input_list)
        assert actual_output == expected_output, f"Falha: Entrada {input_list}, Esperado {expected_output}, Obtido {actual_output}"
        print(f"Teste PASSA para entrada {input_list}. Resultado: {actual_output}")
    except AssertionError as e:
        print(f"Teste FALHA para entrada {input_list}: {e}")
    except Exception as e:
        print(f"Erro inesperado ao testar {input_list}: {e}")

# Cenários de Teste (incluindo edge cases)
test_cases = [
    ([1, 2, 3, 4, 5], [4, 8]),  # Caso comum funcional
    ([], []),                   # Edge case: Lista vazia
    ([1, 3, 5, 7], []),         # Edge case: Nenhum par
    ([2, 4, 6], [4, 8, 12])     # Caso comum simples
]

print("--- Iniciando Testes de Síntese NL (Python) ---")
for input_list, expected in test_cases:
    run_test(input_list, expected)
print("--- Testes Concluídos ---")