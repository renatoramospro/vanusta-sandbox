import ctypes
import os

# Simulação de uma função alvo que queremos instrumentar
def target_function(x):
    return x * 2

# Nosso "contador" (instrumentação)
call_count = 0
def instrumentation_hook():
    global call_count
    call_count += 1
    print(f"[Instrumentação] Chamada detectada! Total: {call_count}")

# O equívoco comum: não salvar registradores.
# Se a função de instrumentação alterar RAX, o retorno da função original é corrompido.
def instrumented_wrapper(func, *args):
    # 1. Salvar estado (simulado)
    # 2. Executar hook
    instrumentation_hook()
    # 3. Restaurar estado e executar original
    return func(*args)

# Teste de Paridade
def test_parity():
    original_val = target_function(10)
    instrumented_val = instrumented_wrapper(target_function, 10)
    
    print(f"Original: {original_val}, Instrumentado: {instrumented_val}")
    assert original_val == instrumented_val, "Falha na paridade: O retorno foi alterado!"
    print("Sucesso: A semântica foi preservada.")

if __name__ == "__main__":
    test_parity()