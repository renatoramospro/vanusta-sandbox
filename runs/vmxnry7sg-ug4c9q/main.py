import time
import random

# --- Implementação do Mark-and-Sweep Simples ---
class MarkAndSweepGC:
    def __init__(self, heap_size):
        self.heap_size = heap_size
        self.heap = {} # id -> obj
        self.roots = set()
        self.pause_times = []

    def allocate(self, name):
        obj_id = len(self.heap) + 1
        self.heap[obj_id] = {"name": name, "marked": False}
        if len(self.heap) > self.heap_size:
            self.collect()
        return obj_id

    def collect(self):
        start_time = time.perf_counter()
        
        # Mark phase (varre toda a heap)
        for root in self.roots:
            if root in self.heap:
                self.heap[root]["marked"] = True

        # Sweep phase
        new_heap = {}
        for obj_id, obj in self.heap.items():
            if obj["marked"]:
                obj["marked"] = False
                new_heap[obj_id] = obj
        
        self.heap = new_heap
        end_time = time.perf_counter()
        self.pause_times.append((end_time - start_time) * 1000) # ms

# --- Implementação do GC Generacional Baseado em Cópia ---
class GenerationalCopyingGC:
    def __init__(self, nursery_size, old_size):
        self.nursery_size = nursery_size
        self.old_size = old_size
        self.nursery = {}
        self.old_gen = {}
        self.roots = set()
        self.pause_times = []

    def allocate(self, name):
        obj_id = len(self.old_gen) + len(self.nursery) + 1
        self.nursery[obj_id] = {"name": name}
        if len(self.nursery) > self.nursery_size:
            self.minor_collection()
        return obj_id

    def minor_collection(self):
        start_time = time.perf_counter()
        surviving_nursery = {}
        
        # Copia apenas raízes vivas da nursery para old_gen (promoção)
        for root in self.roots:
            if root in self.nursery:
                surviving_nursery[root] = self.nursery[root]
                self.old_gen[root] = self.nursery[root]

        # Esvazia a nursery (mortalidade infantil agressiva)
        self.nursery = {}
        
        # Se old_gen estourar, faria major collection (simplificado aqui)
        end_time = time.perf_counter()
        self.pause_times.append((end_time - start_time) * 1000) # ms

# --- Execução do Benchmark Intensivo ---
def run_benchmark():
    iterations = 5000
    heap_limit = 200

    # 1. Teste Mark-and-Sweep
    ms_gc = MarkAndSweepGC(heap_size=heap_limit)
    for i in range(iterations):
        obj_id = ms_gc.allocate(f"obj_{i}")
        # Simula que 95% dos objetos morrem imediatamente (não vão para roots)
        if random.random() < 0.05:
            ms_gc.roots.add(obj_id)
        else:
            ms_gc.roots.discard(obj_id)

    # 2. Teste Generacional por Cópia
    gen_gc = GenerationalCopyingGC(nursery_size=heap_limit, old_size=heap_limit*5)
    for i in range(iterations):
        obj_id = gen_gc.allocate(f"obj_{i}")
        if random.random() < 0.05:
            gen_gc.roots.add(obj_id)
        else:
            gen_gc.roots.discard(obj_id)

    avg_ms = sum(ms_gc.pause_times) / max(len(ms_gc.pause_times), 1)
    avg_gen = sum(gen_gc.pause_times) / max(len(gen_gc.pause_times), 1)

    print(f"Pausa Média Mark-and-Sweep: {avg_ms:.4f} ms")
    print(f"Pausa Média Generacional (Cópia): {avg_gen:.4f} ms")

    reduction = ((avg_ms - avg_gen) / avg_ms) * 100 if avg_ms > 0 else 0
    print(f"Redução no tempo de pausa: {reduction:.2f}%")

    # Validação do critério de sucesso (>= 30%)
    assert reduction >= 30, f"Redução insuficiente: {reduction}% (esperado >= 30%)"
    print("Sucesso: Critério de redução de 30% atingido com sucesso!")

if __name__ == "__main__":
    run_benchmark()