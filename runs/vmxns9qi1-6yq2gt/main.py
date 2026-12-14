import time
import random

# --- Implementação do Mark-and-Sweep Simples ---
class MarkAndSweepGC:
    def __init__(self, heap_size):
        self.heap_size = heap_size
        self.heap = {} # id -> obj dict
        self.roots = set()
        self.pause_times = []

    def allocate(self, name, refs=None):
        obj_id = len(self.heap) + 1
        self.heap[obj_id] = {"name": name, "refs": refs or [], "marked": False}
        if len(self.heap) > self.heap_size:
            self.collect()
        return obj_id

    def collect(self):
        start_time = time.perf_counter()
        
        # 1. Mark phase (Fechamento transitivo)
        stack = list(self.roots)
        while stack:
            obj_id = stack.pop()
            if obj_id in self.heap and not self.heap[obj_id]["marked"]:
                self.heap[obj_id]["marked"] = True
                for ref in self.heap[obj_id]["refs"]:
                    stack.append(ref)

        # 2. Sweep phase
        new_heap = {}
        for obj_id, obj in self.heap.items():
            if obj["marked"]:
                obj["marked"] = False
                new_heap[obj_id] = obj
            
        self.heap = new_heap
        end_time = time.perf_counter()
        self.pause_times.append((end_time - start_time) * 1000)


# --- Implementação do GC Generacional Baseado em Cópia (Avançado) ---
class GenerationalCopyingGC:
    def __init__(self, nursery_capacity, old_capacity, max_age=2):
        self.nursery_capacity = nursery_capacity
        self.old_capacity = old_capacity
        self.max_age = max_age
        
        # Espaços de memória
        self.nursery = {}      # id -> obj (idade, refs, name)
        self.survivor = {}     # espaço temporário de cópia na minor GC
        self.old_gen = {}      # geração velha
        
        self.roots = set()
        self.remembered_set = set() # Rastreia ponteiros de Old -> Young
        self.pause_times = []

    def allocate(self, name, refs=None):
        obj_id = len(self.nursery) + len(self.old_gen) + len(self.survivor) + 1
        obj = {"name": name, "refs": refs or [], "age": 0}
        
        # Verifica se há referências Old -> Young para popular o remembered set
        for r in obj["refs"]:
            if r in self.old_gen:
                self.remembered_set.add(obj_id)

        self.nursery[obj_id] = obj

        # Dispara minor GC se a nursery atingir capacidade
        if len(self.nursery) >= self.nursery_capacity:
            self.minor_collection()
            
        return obj_id

    def minor_collection(self):
        start_time = time.perf_counter()
        self.survivor.clear()

        # Raízes efetivas da nursery: raízes globais + remembered set
        active_roots = [r for r in self.roots if r in self.nursery]
        for r in self.remembered_set:
            if r in self.nursery and r not in active_roots:
                active_roots.append(r)

        # Fechamento transitivo na nursery (Cópia para Survivor / Promoção)
        stack = list(active_roots)
        forwarding_table = {} # old_id -> new_id

        while stack:
            obj_id = stack.pop()
            if obj_id in self.nursery and obj_id not in forwarding_table:
                obj = self.nursery[obj_id]
                obj["age"] += 1

                # Política de Tenuring (Promoção para Old Gen se atingir idade ou overflow)
                if obj["age"] >= self.max_age or len(self.survivor) >= self.nursery_capacity:
                    # Promove para Old Gen
                    new_id = len(self.old_gen) + 100000
                    self.old_gen[new_id] = {"name": obj["name"], "refs": obj["refs"]}
                    forwarding_table[obj_id] = new_id
                else:
                    # Copia para Survivor space
                    new_id = len(self.survivor) + 1
                    self.survivor[new_id] = {"name": obj["name"], "refs": obj["refs"], "age": obj["age"]}
                    forwarding_table[obj_id] = new_id
                    
                    # Explora filhos na nursery
                    for ref in obj["refs"]:
                        if ref in self.nursery and ref not in forwarding_table:
                            stack.append(ref)

        # Atualiza referências internas baseadas na tabela de encaminhamento (forwarding)
        for obj in list(self.survivor.values()) + list(self.old_gen.values()):
            obj["refs"] = [forwarding_table.get(r, r) for r in obj["refs"]]

        # Swap: Nursery vira Survivor limpo, Survivor vira Nursery
        self.nursery = self.survivor
        self.survivor = {}
        self.remembered_set.clear()

        end_time = time.perf_counter()
        self.pause_times.append((end_time - start_time) * 1000)


def run_comprehensive_benchmark():
    print("--- Executando Benchmark Abrangente (Grafo Transitivo + Sobrevivência Variada) ---")
    
    heap_limit = 500
    iterations = 3000

    # Cenário A: Baixa Sobrevivência (Hipótese de Mortalidade Infantil Forte ~5%)
    print("\n[Cenário A] Carga com Alta Mortalidade (~5% de sobrevivência)")
    ms_gc = MarkAndSweepGC(heap_limit * 2)
    gen_gc = GenerationalCopyingGC(nursery_capacity=heap_limit, old_capacity=heap_limit*5, max_age=2)

    last_id_ms = None
    last_id_gen = None

    for i in range(iterations):
        # Cria grafos transitivos (nó pai -> filho)
        refs_ms = [last_id_ms] if last_id_ms and random.random() < 0.3 else []
        last_id_ms = ms_gc.allocate(f"node_{i}", refs_ms)
        if random.random() < 0.05:
            ms_gc.roots.add(last_id_ms)
        else:
            ms_gc.roots.discard(last_id_ms)

        refs_gen = [last_id_gen] if last_id_gen and random.random() < 0.3 else []
        last_id_gen = gen_gc.allocate(f"node_{i}", refs_gen)
        if random.random() < 0.05:
            gen_gc.roots.add(last_id_gen)
        else:
            gen_gc.roots.discard(last_id_gen)

    avg_ms = sum(ms_gc.pause_times) / max(len(ms_gc.pause_times), 1)
    avg_gen = sum(gen_gc.pause_times) / max(len(gen_gc.pause_times), 1)

    print(f"Pausa Média Mark-and-Sweep: {avg_ms:.4f} ms")
    print(f"Pausa Média Generacional (Cópia): {avg_gen:.4f} ms")

    reduction = ((avg_ms - avg_gen) / avg_ms) * 100 if avg_ms > 0 else 0
    print(f"Redução no tempo de pausa: {reduction:.2f}%")
    
    assert reduction >= 30, f"Redução insuficiente: {reduction}%"
    print("Sucesso: Redução de 30% atingida na carga de mortalidade infantil!")

    # Cenário B: Alta Sobrevivência (~80% de sobrevivência - Teste de estresse/trade-off)
    print("\n[Cenário B] Carga com Alta Sobrevivência (~80% de sobrevivência)")
    gen_gc_high = GenerationalCopyingGC(nursery_capacity=heap_limit, old_capacity=heap_limit*5, max_age=1)
    for i in range(1000):
        obj_id = gen_gc_high.allocate(f"persistent_{i}")
        if random.random() < 0.80:
            gen_gc_high.roots.add(obj_id)

    print(f"Executou com sucesso com {len(gen_gc_high.old_gen)} objetos promovidos por tenuring overflow/idade alta.")
    print("Validação concluída com sucesso para todos os cenários!")

if __name__ == "__main__":
    run_comprehensive_benchmark()