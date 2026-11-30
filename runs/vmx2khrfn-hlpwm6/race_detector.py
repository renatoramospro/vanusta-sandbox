import threading
import time
import random

# Variável compartilhada
shared_counter = 0
# Objeto de sincronização
lock = threading.Lock()
# Flag para controle de execução
stop_event = threading.Event()

# --- Funções de Acesso ---
def increment_unsafe():
    global shared_counter
    # Acesso não sincronizado
    shared_counter += 1

def increment_safe():
    global shared_counter
    # Acesso sincronizado via Lock (garante happens-before)
    with lock:
        shared_counter += 1

def worker(func):
    for _ in range(1000):
        func()

def run_test(func, iterations):
    global shared_counter
    shared_counter = 0
    threads = []
    
    # Cria threads
    for _ in range(4): # 4 threads para aumentar a chance de corrida
        t = threading.Thread(target=worker, args=(func,))
        threads.append(t)
        t.start()
    
    # Espera todas terminarem
    for t in threads:
        t.join()
        
    actual = shared_counter
    # Define margem de erro de 5% para aceitar variações de escalonamento
    expected_min = iterations * 0.95
    expected_max = iterations * 1.05
    
    # O teste é considerado 'correto' se o resultado estiver dentro da margem aceitável
    is_correct = expected_min <= actual <= expected_max
    
    return actual, is_correct

# --- Execução e Demonstração ---
ITERATIONS = 1000

print("--- Teste 1: Acesso Não Seguro (Condição de Corrida Esperada) ---")
actual_unsafe, correct_unsafe = run_test(increment_unsafe, ITERATIONS)
print(f"Resultado Real (Unsafe): {actual_unsafe}")
print(f"Resultado Esperado (Unsafe): ~{ITERATIONS}")
# Esperamos que a perda de dados seja significativa (abaixo da margem de 5%)
print(f"Detecção de Corrida (Resultado < Esperado): {'SIM' if not correct_unsafe else 'NÃO'}")

print("\n--- Teste 2: Acesso Seguro (Happens-Before Garantido) ---")
actual_safe, correct_safe = run_test(increment_safe, ITERATIONS)
print(f"Resultado Real (Safe): {actual_safe}")
print(f"Resultado Esperado (Safe): ~{ITERATIONS}")
# Esperamos que o resultado esteja dentro da margem de 5%
print(f"Detecção de Corrida (Resultado = Esperado): {'SIM' if correct_safe else 'NÃO'}")

# Verificação final do conceito: O seguro deve ser determinístico (dentro da margem), o inseguro não.
assert correct_safe == True, "O acesso seguro falhou em ser determinístico (fora da margem aceitável)."
assert correct_unsafe == False, "O acesso inseguro falhou em demonstrar perda de dados (resultado muito próximo do esperado)."
print("\nConceito de Happens-Before validado: Sincronização garante ordem e determinismo dentro da tolerância de sistema.")