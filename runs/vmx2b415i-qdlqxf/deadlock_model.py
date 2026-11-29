import threading
import time
import sys

# Locks
lock_A = threading.Lock()
lock_B = threading.Lock()

# Thread 1: A -> B
def thread_one():
    print("Thread 1: Tentando adquirir Lock A...")
    lock_A.acquire()
    print("Thread 1: Lock A adquirido. Esperando Lock B...")
    time.sleep(0.1) # Pequeno delay para garantir que T2 adquira A primeiro
    lock_B.acquire() # Bloqueia aqui se T2 já tem B
    print("Thread 1: Lock B adquirido. Liberando...")
    lock_B.release()
    lock_A.release()

# Thread 2: B -> A
def thread_two():
    print("Thread 2: Tentando adquirir Lock B...")
    lock_B.acquire()
    print("Thread 2: Lock B adquirido. Esperando Lock A...")
    time.sleep(0.1) # Pequeno delay para garantir que T1 adquira A primeiro
    lock_A.acquire() # Bloqueia aqui se T1 já tem A
    print("Thread 2: Lock A adquirido. Liberando...")
    lock_A.release()
    lock_B.release()

# --- Simulação e Modelagem ---
print("--- Iniciando simulação de Deadlock (A->B, B->A) ---")
t1 = threading.Thread(target=thread_one)
t2 = threading.Thread(target=thread_two)

# Para garantir o deadlock em ambiente de teste, precisamos de um controle mais fino,
# mas para demonstração conceitual, vamos apenas configurar o cenário.
# Nota: Em execução real, o OS pode agendar de forma diferente.
# Para fins de demonstração estática, assumimos a ordem de aquisição.

# Grafo de Dependência (Baseado na ordem de aquisição):
# T1 precisa de A, depois B. T2 precisa de B, depois A.
# Dependência de Locks: A -> B (T1 espera por B após ter A)
#                     B -> A (T2 espera por A após ter B)

# Ciclo detectado: A -> B -> A
print("\n--- Análise Estática do Grafo de Dependência ---")
print("Lock A é adquirido primeiro por T1, depois T2 espera por A (após ter B).")
print("Lock B é adquirido primeiro por T2, depois T1 espera por B (após ter A).")
print("Ciclo de espera: Lock A -> Lock B -> Lock A")

# Tentativa de execução (pode não travar deterministicamente em todos os ambientes de teste)
# Para este experimento, o foco é a modelagem, não a travação do processo.
try:
    t1.start()
    t2.start()
    t1.join(timeout=1)
    t2.join(timeout=1)
    if t1.is_alive() or t2.is_alive():
        print("\n[OBSERVAÇÃO] Threads podem estar em estado de espera (Deadlock potencial/real).")
    else:
        print("\n[OBSERVAÇÃO] Threads terminaram sem deadlock (agendamento favorável).")
except Exception as e:
    print(f"Erro durante a execução: {e}")

print("Experimento concluído. O ciclo de dependência é A -> B -> A.")