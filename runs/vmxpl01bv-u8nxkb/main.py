class CFGInstrumenter:
    def __init__(self):
        # Mapeia ID do bloco para contagem de execução
        self.counters = {"E": 0, "X": 0, "Y": 0, "S": 0}
        
    def execute(self, iterations):
        # Simulação do CFG: E -> (X ou Y) -> S
        for i in range(iterations):
            self.counters["E"] += 1 # Entrada
            if i < 2:
                self.counters["X"] += 1 # Bloco X
            else:
                self.counters["Y"] += 1 # Bloco Y
            self.counters["S"] += 1 # Saída

    def report(self):
        print(f"Frequências: {self.counters}")
        total_blocks = len(self.counters)
        covered = sum(1 for v in self.counters.values() if v > 0)
        print(f"Cobertura de blocos: {(covered/total_blocks)*100:.1f}%")

# Teste: 3 iterações (i=0, 1, 2)
# E=3, X=2, Y=1, S=3
instrumenter = CFGInstrumenter()
instrumenter.execute(3)
instrumenter.report()

# Demonstração de falha RMW (Concorrência)
import threading
def race_condition_demo():
    counter = [0]
    def inc():
        for _ in range(1000):
            # Simulação de RMW não atômico: read, add, write
            tmp = counter[0]
            counter[0] = tmp + 1
            
    threads = [threading.Thread(target=inc) for _ in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"Contador final (esperado 10000, real {counter[0]}): {counter[0]}")

race_condition_demo()