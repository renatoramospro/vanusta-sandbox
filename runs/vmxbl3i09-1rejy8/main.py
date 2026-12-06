path=main.py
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
    
    true_positives = 0
    false_positives = 0
    total_threats = 0
    total_legit = 0
    
    # Gerador determinístico para reprodutibilidade
    random.seed(42)
    
    for _ in range(num_scenarios):
        is_actual_cheat = random.choice([True, False])
        
        if is_actual_cheat:
            total_threats += 1
            # Gera um endereço fora do heap do jogo (ex: região de sistema ou heap de outro processo)
            if random.random() > 0.5:
                address = random.randint(0x00000000, manager.heap_start - 1)
            else:
                address = random.randint(manager.heap_end + 1, 0x7FFFFFFF)
            size = random.randint(4, 64)
        else:
            total_legit += 1
            # Gera um endereço estritamente dentro do heap do jogo
            address = random.randint(manager.heap_start, manager.heap_end - 100)
            size = random.randint(4, 32)
            
        result = manager.validate_access(address, size)
        
        if is_actual_cheat:
            if result != "LEGITIMATE":
                true_positives += 1
        else:
            if result != "LEGITIMATE":
                false_positives += 1

    detection_rate = (true_positives / total_threats) * 100 if total_threats > 0 else 0
    fp_rate = (false_positives / total_legit) * 100 if total_legit > 0 else 0
    
    print(f"Cenários Totais Simulados: {num_scenarios}")
    print(f"Ameaças Reais: {total_threats} | Detectadas com Sucesso: {true_positives}")
    print(f"Acessos Legítimos: {total_legit} | Falsos Alertas: {false_positives}")
    print(f"Taxa de Detecção: {detection_rate:.2f}%")
    print(f"Taxa de Falsos Positivos: {fp_rate:.2f}%")
    
    # Assertivas para validar o comportamento esperado no ambiente de teste
    assert detection_rate >= 90.0, f"Taxa de detecção abaixo do esperado: {detection_rate}%"
    assert fp_rate < 10.0, f"Taxa de falsos positivos alta demais: {fp_rate}%"

if __name__ == "__main__":
    run_simulation(100)