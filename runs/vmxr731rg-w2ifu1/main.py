class MemoryRegion:
    def __init__(self, name):
        self.name = name
        self.access_cost = 10  # Custo base de acesso (ex: cache miss)

class AnalysisEngine:
    def __init__(self):
        self.regions = {}

    def add_access(self, pointer_id, region_name):
        if region_name not in self.regions:
            self.regions[region_name] = MemoryRegion(region_name)
        return self.regions[region_name]

    def estimate_cost(self, p1, p2):
        # Modelo Flat: Assume que qualquer par de ponteiros pode colidir
        flat_cost = 20 
        
        # Modelo Region-Based: Se regiões são diferentes, custo é independente
        if p1.region != p2.region:
            return 10 # Custo reduzido por independência
        return flat_cost

class Pointer:
    def __init__(self, id, region):
        self.id = id
        self.region = region

# Simulação
engine = AnalysisEngine()
p1 = Pointer("ptr1", engine.add_access("ptr1", "Region_A"))
p2 = Pointer("ptr2", engine.add_access("ptr2", "Region_B"))

# Demonstração do equívoco:
# Se tratássemos como Flat, o custo seria sempre 20 (pior caso).
# Com regiões, identificamos que o custo é 10.
cost = engine.estimate_cost(p1, p2)
print(f"Custo estimado para acesso independente: {cost}")

assert cost == 10, "Falha: O motor deveria identificar independência entre regiões!"
print("Sucesso: Motor identificou independência e reduziu o custo.")