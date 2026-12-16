import time
import array

class ShadowMemoryManager:
    def __init__(self, size=1024):
        # Shadow memory: 0 = livre, 1 = alocado
        self.shadow = bytearray(size)
        self.size = size

    def allocate(self, addr, length):
        for i in range(addr, addr + length):
            self.shadow[i] = 1 # Marca como alocado

    def free(self, addr, length):
        for i in range(addr, addr + length):
            self.shadow[i] = 0 # Marca como livre

    def check_access(self, addr):
        return self.shadow[addr] == 1

def benchmark():
    # Setup
    manager = ShadowMemoryManager(1024)
    manager.allocate(10, 5)
    
    # Teste de Cobertura (Detecção de acessos fora de escopo)
    assert manager.check_access(12) == True, "Falha na detecção: Acesso válido negado"
    assert manager.check_access(20) == False, "Falha na detecção: Acesso inválido não detectado"
    
    # Medição de Overhead
    iterations = 100000
    
    # Nativo (simulado)
    start = time.perf_counter()
    for i in range(iterations):
        _ = 1 # Operação nativa
    end_native = time.perf_counter() - start
    
    # Com verificação (Shadow Memory)
    start = time.perf_counter()
    for i in range(iterations):
        _ = manager.check_access(12)
    end_checked = time.perf_counter() - start
    
    overhead = ((end_checked - end_native) / end_native) * 100
    print(f"Overhead de verificação: {overhead:.2f}%")
    return overhead

if __name__ == "__main__":
    ov = benchmark()
    if ov <= 25.0:
        print("Status: APROVADO (Overhead dentro do limite)")
    else:
        print("Status: REPROVADO (Overhead acima do limite)")