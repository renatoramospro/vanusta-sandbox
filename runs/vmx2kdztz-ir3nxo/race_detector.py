import threading
import time

# Variável compartilhada
shared_counter = 0
# Objeto de sincronização
lock = threading.Lock()
# Flag para controle de execução
stop_event = threading.Event()

def increment_unsafe():
    """Acesso não sincronizado (Condição de Corrida)"""
    global shared_counter
    while not stop_event.is_set():
        # Simula a operação R-I-W que pode ser interrompida
        current = shared_counter
        time.sleep(0.00001) # Pequeno delay para forçar interrupção
        shared_counter = current + 1

def increment_safe():
    """Acesso sincronizado (Happens-Before garantido pelo Lock)"""
    global shared_counter
    while not stop_event.is_set():
        with lock:
            # A aquisição e liberação do lock estabelece uma relação happens-before
            shared_counter += 1
        time.sleep(0.00001)

def run_test(target_func, iterations=1000):
    """Executa o teste e retorna o resultado esperado vs. real."""
    global shared_counter
    shared_counter = 0
    stop_event.clear()
    
    t = threading.Thread(target=target_func)
    t.start()
    
    # Executa por um tempo fixo para garantir que ocorram múltiplas iterações
    time.sleep(0.1) 
    stop_event.set()
    t.join()
    
    # Em um cenário real, iteramos 'iterations' vezes, mas aqui usamos tempo para simular
    # O resultado esperado é próximo de 1000 (ou o número de ciclos executados)
    expected = iterations 
    actual = shared_counter
    
    # Para este experimento simples, verificamos se o resultado é determinístico (próximo do esperado)
    # Em caso de corrida, o resultado será < 1000.
    is_correct = abs(actual - expected) < 10 # Tolerância pequena para simulação
    
    return actual, is_correct

# --- Execução e Demonstração ---
ITERATIONS = 1000

print("--- Teste 1: Acesso Não Seguro (Condição de Corrida Esperada) ---")
# Nota: Devido ao sleep, o resultado não será *exatamente* 1000, mas será menor que o esperado
actual_unsafe, correct_unsafe = run_test(increment_unsafe, ITERATIONS)
print(f"Resultado Real (Unsafe): {actual_unsafe}")
print(f"Resultado Esperado (Unsafe): ~{ITERATIONS}")
print(f"Detecção de Corrida (Resultado < Esperado): {'SIM' if not correct_unsafe else 'NÃO'}")

print("\n--- Teste 2: Acesso Seguro (Happens-Before Garantido) ---")
actual_safe, correct_safe = run_test(increment_safe, ITERATIONS)
print(f"Resultado Real (Safe): {actual_safe}")
print(f"Resultado Esperado (Safe): ~{ITERATIONS}")
print(f"Detecção de Corrida (Resultado = Esperado): {'SIM' if correct_safe else 'NÃO'}")

# Verificação final do conceito: O seguro deve ser determinístico, o inseguro não.
assert correct_safe == True, "O acesso seguro falhou em ser determinístico."
assert correct_unsafe == False, "O acesso inseguro falhou em demonstrar perda de dados."
print("\nConceito de Happens-Before validado: Sincronização garante ordem e determinismo.")