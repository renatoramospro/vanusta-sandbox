def fibonacci_recursive(n):
    if n <= 1:
        return n
    return fibonacci_recursive(n-1) + fibonacci_recursive(n-2)

def fibonacci_iterative(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def run_test(n):
    try:
        rec_result = fibonacci_recursive(n)
        iter_result = fibonacci_iterative(n)
        assert rec_result == iter_result, f"Falha de consistência em n={n}: Recursivo={rec_result}, Iterativo={iter_result}"
        print(f"Teste para n={n} PASSA. Resultado: {rec_result}")
    except AssertionError as e:
        print(f"Teste para n={n} FALHA: {e}")
    except Exception as e:
        print(f"Erro inesperado ao testar n={n}: {e}")

# Testes de caso (incluindo edge cases)
test_cases = [0, 1, 2, 5, 10]
print("--- Iniciando Testes de Síntese Fibonacci ---")
for n in test_cases:
    run_test(n)
print("--- Testes Concluídos ---")