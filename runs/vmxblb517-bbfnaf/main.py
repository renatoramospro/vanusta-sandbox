import random

class GameMemoryManager:
    def __init__(self):
        # Simulamos o espaço de endereçamento definindo o heap legítimo do jogo
        # Exemplo: Heap do jogo ocupa o intervalo de 0x10000000 a 0x1FFFFFFF
        self.heap_start = 0x10000000
        self.heap_end = 0x1FFFFFFF
        
        # Páginas protegidas (Guard Pages) simuladas dentro ou adjacentes ao heap
        self.guard_pages = [
            (0x15000000, 0x15000FFF),
        ]

    def validate_access(self, address, size, access_type="read"):
        """
        Valida se um acesso de leitura/escrita está ocorrendo estritamente
        dentro do heap válido e se não viola páginas protegidas.
        """
        target_end = address + size - 1
        
        # 1. Verifica se atinge uma página protegida (Guard Page)
        for g_start, g_end in self.guard_pages:
            if not (target_end < g_start or address > g_end):
                return "DETECTED_GUARD_PAGE_VIOLATION"
                
        # 2. Verifica se o bloco inteiro está dentro dos limites do heap
        if address >= self.heap_start and target_end <= self.heap_end:
            return "LEGITIMATE"
        
        # 3. Caso contrário, é um acesso fora do heap (potencial cheat / scanner)
        return "DETECTED_OUT_OF_BOUNDS"

def run_simulation(num_scenarios=100):
    manager = GameMemoryManager()
    
    detected_count = 0
    false_positives = 0
    legitimate_total = 0
    malicious_total = 0
    
    # Semente fixa para reproducibilidade
    random.seed(42)
    
    for i in range(num_scenarios):
        # Definimos aleatoriamente se o cenário é legítimo (80%) ou malicioso/fora do heap (20%)
        is_malicious = random.random() < 0.20
        
        if is_malicious:
            malicious_total += 1
            # Gera endereços claramente fora do heap ou atingindo guard pages
            if random.random() < 0.5:
                address = random.randint(0x00000000, 0x0FFFFFFF) # Abaixo do heap
            elif random.random() < 0.8:
                address = random.randint(0x20000000, 0x3FFFFFFF) # Acima do heap
            else:
                address = 0x15000000 # Alvo em guard page
            size = random.choice([4, 8, 64, 512])
        else:
            legitimate_total += 1
            # Gera endereços estritamente dentro do heap
            address = random.randint(manager.heap_start, manager.heap_end - 1024)
            size = random.choice([4, 8, 16, 32])
            
        result = manager.validate_access(address, size)
        
        if is_malicious:
            if result in ["DETECTED_OUT_OF_BOUNDS", "DETECTED_GUARD_PAGE_VIOLATION"]:
                detected_count += 1
        else:
            if result != "LEGITIMATE":
                false_positives += 1

    detection_rate = (detected_count / malicious_total) * 100 if malicious_total > 0 else 0
    fp_rate = (false_positives / legitimate_total) * 100 if legitimate_total > 0 else 0
    
    print(f"Total de cenários: {num_scenarios}")
    print(f"Cenários maliciosos: {malicious_total} | Detectados: {detected_count} ({detection_rate:.2f}%)")
    print(f"Cenários legítimos: {legitimate_total} | Falsos positivos: {false_positives} ({fp_rate:.2f}%)")
    
    # Asserts para validação automática do teste
    assert detection_rate >= 95.0, f"Taxa de detecção abaixo do esperado: {detection_rate}%"
    assert fp_rate < 5.0, f"Taxa de falsos positivos alta demais: {fp_rate}%"

if __name__ == "__main__":
    run_simulation(100)