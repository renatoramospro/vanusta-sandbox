path=detector.py
import threading
import time

class VectorClock:
    def __init__(self, num_threads, tid):
        self.num_threads = num_threads
        self.tid = tid
        self.clock = [0] * num_threads

    def increment(self):
        self.clock[self.tid] += 1

    def update(self, other_clock):
        for i in range(self.num_threads):
            self.clock[i] = max(self.clock[i], other_clock[i])

    def happens_before(self, other_clock):
        """Retorna True se self ocorreu antes de other_clock."""
        return all(self.clock[i] <= other_clock[i] for i in range(self.num_threads)) and \
               any(self.clock[i] < other_clock[i] for i in range(self.num_threads))

    def concurrent(self, other_clock):
        """Retorna True se os relógios são concorrentes (nenhum happens-before o outro)."""
        hb1 = self.happens_before(other_clock)
        hb2 = other_clock.happens_before(self)
        # Se não há hb em nenhuma direção e os relógios não são idênticos, são concorrentes
        return not hb1 and not hb2 and self.clock != other_clock

    def clone(self):
        vc = VectorClock(self.num_threads, self.tid)
        vc.clock = list(self.clock)
        return vc

class SharedVariable:
    def __init__(self, num_threads):
        self.last_write_clock = VectorClock(num_threads, 0)
        self.last_write_tid = -1
        self.read_clocks = [] # Lista de tuplas (tid, clock)
        self.lock = threading.Lock()

    def access(self, tid, is_write, current_clock):
        with self.lock:
            # Verifica race com último acesso de escrita
            if self.last_write_tid != -1 and self.last_write_tid != tid:
                if not self.last_write_clock.happens_before(current_clock) and \
                   not current_clock.happens_before(self.last_write_clock):
                    return f"DATA RACE DETECTADO: Thread {tid} e Thread {self.last_write_tid} acessaram concorrentemente!"

            # Verifica race com leituras anteriores se o acesso atual for escrita
            if is_write:
                for r_tid, r_clock in self.read_clocks:
                    if r_tid != tid:
                        if not r_clock.happens_before(current_clock) and \
                           not current_clock.happens_before(r_clock):
                            return f"DATA RACE DETECTADO: Escrita da Thread {tid} conflita com leitura da Thread {r_tid}!"
                self.last_write_clock = current_clock.clone()
                self.last_write_tid = tid
            else:
                self.read_clocks.append((tid, current_clock.clone()))

        return "Acesso seguro."

# Teste Prático simulando cenários
def run_experiment():
    num_threads = 2
    var = SharedVariable(num_threads)
    
    vc0 = VectorClock(num_threads, 0)
    vc1 = VectorClock(num_threads, 1)

    # Cenário 1: Acessos concorrentes sem sincronização (Data Race esperado)
    print("--- Cenário 1: Concorrente sem sincronização ---")
    vc0.increment() # T0 escreve
    res1 = var.access(0, is_write=True, current_clock=vc0)
    print(f"T0 Write: {res1}")

    vc1.increment() # T1 lê sem sincronizar com T0
    res2 = var.access(1, is_write=False, current_clock=vc1)
    print(f"T1 Read: {res2}")

    # Cenário 2: Acessos com sincronização (Happens-Before estabelecido)
    print("\n--- Cenário 2: Com Sincronização (Lock) ---")
    var2 = SharedVariable(num_threads)
    
    vc0_t2 = VectorClock(num_threads, 0)
    vc0_t2.increment()
    res_w = var2.access(0, is_write=True, current_clock=vc0_t2)
    print(f"T0 Write: {res_w}")

    # Simula liberação/aquisição de lock: T1 sincroniza com o relógio de T0
    vc1_t2 = VectorClock(num_threads, 1)
    vc1_t2.update(vc0_t2) # Estabelece Happens-Before: T0 -> T1
    vc1_t2.increment()
    res_r = var2.access(1, is_write=False, current_clock=vc1_t2)
    print(f"T1 Read (após sincronização): {res_r}")

if __name__ == "__main__":
    run_experiment()