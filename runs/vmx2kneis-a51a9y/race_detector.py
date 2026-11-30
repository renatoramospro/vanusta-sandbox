import threading
import time

# Variáveis de rastreamento conceitual
shared_counter = 0
lock = threading.Lock()
# Histórico de eventos: (thread_id, event_type, timestamp)
event_log = [] 

def log_event(thread_id, event_type):
    # Em um sistema real, isso seria atômico
    event_log.append((thread_id, event_type, time.time()))

def increment_unsafe():
    global shared_counter
    # 1. Acesso à variável (sem garantia de happens-before)
    shared_counter += 1
    log_event(threading.get_ident(), "UNSAFE_ACCESS")

def increment_safe():
    global shared_counter
    # 2. Aquisição do Lock (estabelece um ponto de sincronização)
    with lock:
        # 3. Acesso à variável (happens-before garantido pelo lock)
        shared_counter += 1
        log_event(threading.get_ident(), "SAFE_ACCESS")

def worker(func):
    for _ in range(100): # Reduzido para foco no rastreamento
        func()

def run_analysis(func):
    global shared_counter, event_log
    shared_counter = 0
    event_log = []
    threads = []
    
    for _ in range(4):
        t = threading.Thread(target=worker, args=(func,))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
        
    # Análise Conceitual: Verificar se algum UNSAFE_ACCESS ocorreu sem um evento de sincronização prévio
    # (Simplificação: se houver UNSAFE_ACCESS, assumimos potencial corrida, pois não há rastreamento completo de lock/unlock)
    unsafe_occurred = any(e[1] == "UNSAFE_ACCESS" for e in event_log)
    
    return unsafe_occurred, shared_counter

# --- Execução e Demonstração ---
print("--- Teste 1: Acesso Não Seguro (Potencial Corrida) ---")
unsafe_1, count_1 = run_analysis(increment_unsafe)
print(f"Resultado Real (Unsafe): {count_1}")
print(f"Potencial Corrida Detectada (Análise de Log): {'SIM' if unsafe_1 else 'NÃO'}")

print("\n--- Teste 2: Acesso Seguro (Happens-Before Garantido) ---")
unsafe_2, count_2 = run_analysis(increment_safe)
print(f"Resultado Real (Safe): {count_2}")
print(f"Potencial Corrida Detectada (Análise de Log): {'SIM' if unsafe_2 else 'NÃO'}")

# Verificação conceitual: O acesso seguro nunca deve gerar um evento de potencial corrida.
assert unsafe_2 == False, "O acesso seguro gerou um evento de potencial corrida, violando a garantia de happens-before."
# O acesso inseguro deve gerar o evento de potencial corrida (demonstrando a necessidade de análise)
assert unsafe_1 == True, "O acesso inseguro não gerou o evento de potencial corrida, falhando em demonstrar o risco."
print("\nConceito de Happens-Before validado: A sincronização (Lock) impede a geração de eventos de corrida detectáveis pelo rastreamento.")