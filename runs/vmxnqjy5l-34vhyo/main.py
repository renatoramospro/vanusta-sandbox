import threading

class VectorClock:
    def __init__(self, num_threads, tid):
        self.num_threads = num_threads
        self.tid = tid
        self.clock = [0] * num_threads

    def increment(self):
        self.clock[self.tid] += 1

    def update(self, other_clock):
        """Atualiza o relógio atual com o máximo componente a componente de outro VectorClock."""
        for i in range(self.num_threads):
            self.clock[i] = max(self.clock[i], other_clock.clock[i])

    def happens_before(self, other_clock):
        """Retorna True se self ocorreu estritamente antes de other_clock."""
        leq = all(self.clock[i] <= other_clock.clock[i] for i in range(self.num_threads))
        lt = any(self.clock[i] < other_clock.clock[i] for i in range(self.num_threads))
        return leq and lt

    def concurrent(self, other_clock):
        """Retorna True se os relógios são concorrentes (nenhum happens-before o outro)."""
        if self.clock == other_clock.clock:
            return False
        hb1 = self.happens_before(other_clock)
        hb2 = other_clock.happens_before(self)
        return not hb1 and not hb2

    def clone(self):
        vc = VectorClock(self.num_threads, self.tid)
        vc.clock = list(self.clock)
        return vc

class SharedVariable:
    def __init__(self, num_threads):
        self.num_threads = num_threads
        self.last_write_clock = VectorClock(num_threads, 0)
        self.last_write_tid = -1
        self.read_clocks = []  # Lista de tuplas (tid, VectorClock)
        self.lock = threading.Lock()

    def access(self, tid, is_write, current_clock):
        """
        Registra um acesso (leitura ou escrita) à variável compartilhada
        e verifica se há data race baseado no modelo happens-before.
        """
        with self.lock:
            races = []
            
            if is_write:
                # 1. Escrita X Escrita concorrente
                if self.last_write_tid != -1 and self.last_write_tid != tid:
                    if self.last_write_clock.concurrent(current_clock):
                        races.append(f"Data Race (Write-Write) entre T{self.last_write_tid} e T{tid}")
                
                # 2. Escrita X Leitura concorrente prévia
                for r_tid, r_clock in self.read_clocks:
                    if r_tid != tid:
                        if r_clock.concurrent(current_clock):
                            races.append(f"Data Race (Read-Write) entre T{r_tid} e T{tid}")

                # Atualiza o estado da última escrita
                self.last_write_clock = current_clock.clone()
                self.last_write_tid = tid
            else:
                # 3. Leitura X Escrita concorrente
                if self.last_write_tid != -1 and self.last_write_tid != tid:
                    if self.last_write_clock.concurrent(current_clock):
                        races.append(f"Data Race (Write-Read) entre T{self.last_write_tid} (Write) e T{tid} (Read)")
                
                # Registra a leitura
                self.read_clocks.append((tid, current_clock.clone()))

            return races

class LockWithHappensBefore:
    def __init__(self, num_threads):
        self.num_threads = num_threads
        self.lock_clock = VectorClock(num_threads, 0)
        self.mutex = threading.Lock()

    def acquire(self, tid, thread_clock):
        with self.mutex:
            thread_clock.update(self.lock_clock)

    def release(self, tid, thread_clock):
        with self.mutex:
            thread_clock.increment()
            self.lock_clock = thread_clock.clone()

def run_experiment():
    print("Iniciando cenários de teste do Detector de Data Race (Happens-Before)...")
    num_threads = 2

    # Cenário 1: Sem Sincronização (Espera-se Data Race)
    print("\n--- Cenário 1: Sem Sincronização (Espera-se Data Race) ---")
    var = SharedVariable(num_threads)

    vc0 = VectorClock(num_threads, 0)
    vc0.increment()
    races_t0 = var.access(0, is_write=True, current_clock=vc0)
    print(f"T0 Write - Races detectadas: {races_t0}")

    vc1 = VectorClock(num_threads, 1)
    vc1.increment()
    races_t1 = var.access(1, is_write=False, current_clock=vc1)
    print(f"T1 Read (sem sincronização) - Races detectadas: {races_t1}")
    assert len(races_t1) > 0, "Falha: Deveria ter detectado data race entre T0(write) e T1(read)!"

    # Cenário 2: Acessos Com Sincronização por Lock (Happens-Before estabelecido, sem race)
    print("\n--- Cenário 2: Com Sincronização por Lock (Espera-se 0 Data Race) ---")
    var2 = SharedVariable(num_threads)
    mutex = LockWithHappensBefore(num_threads)

    vc0_t2 = VectorClock(num_threads, 0)
    mutex.acquire(0, vc0_t2)
    vc0_t2.increment()
    races_w = var2.access(0, is_write=True, current_clock=vc0_t2)
    print(f"T0 Write (dentro do lock) - Races: {races_w}")
    mutex.release(0, vc0_t2)

    vc1_t2 = VectorClock(num_threads, 1)
    mutex.acquire(1, vc1_t2)
    vc1_t2.increment()
    races_r = var2.access(1, is_write=False, current_clock=vc1_t2)
    print(f"T1 Read (após acquire do lock) - Races: {races_r}")
    mutex.release(1, vc1_t2)

    assert len(races_r) == 0, "Falha: Não deveria haver data race pois o lock estabeleceu happens-before!"
    print("Sucesso: Nenhum data race detectado quando protegido por sincronização correta.")

if __name__ == "__main__":
    run_experiment()