import time

class MemoryManager:
    def __init__(self):
        self.heap = {}  # Endereço -> {"data": val, "provenance_id": id}
        self.counter = 0

    def allocate(self, value):
        self.counter += 1
        addr = id(value) # Simula endereço
        self.heap[addr] = {"data": value, "provenance_id": self.counter}
        return addr, self.counter

    def free(self, addr):
        if addr in self.heap:
            del self.heap[addr]

    def access(self, addr, prov_id):
        # Motor de verificação: checa se o ID de proveniência ainda é válido
        if addr not in self.heap:
            return "ERROR: Use-after-free (Invalid Address)"
        if self.heap[addr]["provenance_id"] != prov_id:
            return "ERROR: Provenance Mismatch (Dangling Pointer)"
        return self.heap[addr]["data"]

# Teste de Estresse
mm = MemoryManager()
addr, pid = mm.allocate("Dados Sensíveis")

print(f"Acesso inicial: {mm.access(addr, pid)}")

# Simula Use-After-Free
mm.free(addr)
print(f"Acesso após free: {mm.access(addr, pid)}")

# Simula Reuso de Endereço (Equívoco comum)
addr2, pid2 = mm.allocate("Novos Dados")
print(f"Acesso com ponteiro antigo em endereço reusado: {mm.access(addr, pid)}")