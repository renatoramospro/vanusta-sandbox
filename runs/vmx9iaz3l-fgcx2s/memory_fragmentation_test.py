import random
import time

# Simulação de um "pool" de memória gerenciado
class MemoryPool:
    def __init__(self, total_size):
        self.total_size = total_size
        # Representa blocos livres: (start_address, size)
        self.free_blocks = [(0, total_size)]
        self.allocated_blocks = {}
        self.usage_overhead = 0 # Simula overhead de metadados

    def allocate(self, size):
        # Estratégia de alocação: First Fit
        for i, (start, block_size) in enumerate(self.free_blocks):
            if block_size >= size:
                # Aloca
                self.free_blocks.pop(i)
                
                # Calcula o novo bloco livre restante
                remaining_size = block_size - size
                new_free_block = (start + size, remaining_size)
                
                if remaining_size > 0:
                    self.free_blocks.append(new_free_block)
                
                # Simula overhead de metadados por alocação
                self.usage_overhead += 1 
                return start, size
        return None, None # Falha na alocação

    def deallocate(self, start, size):
        # Em um sistema real, aqui ocorreria a coalescência (unir blocos adjacentes)
        # Para este teste conceitual, apenas marcamos como livre, sem coalescência automática
        self.free_blocks.append((start, size))
        # Ordenar para simular melhor a busca (embora a coalescência seja o ponto chave)
        self.free_blocks.sort()

    def get_current_memory_footprint(self):
        # Footprint = Usado + Overhead
        used_memory = self.total_size - sum(size for _, size in self.free_blocks)
        return used_memory + self.usage_overhead

# --- Cenário de Teste ---
TOTAL_MEMORY = 1024 * 1024  # 1MB
ITERATIONS = 500
BLOCK_SIZE_RANGE = (1024, 8192) # Blocos pequenos a médios

pool = MemoryPool(TOTAL_MEMORY)

# 1. Fase de Fragmentação (Alocar e Desalocar aleatoriamente)
print("--- Fase 1: Gerando Fragmentação ---")
for _ in range(ITERATIONS):
    size = random.randint(*BLOCK_SIZE_RANGE)
    
    # Alocar
    start, allocated_size = pool.allocate(size)
    if start is not None:
        # Simular uso e depois desalocar aleatoriamente
        if random.random() < 0.7: # 70% de chance de desalocar
            pool.deallocate(start, allocated_size)
        # Se não desalocar, mantemos o bloco alocado (simulando uso contínuo)

# 2. Teste de Alocação Grande (Onde a fragmentação causa falha)
LARGE_REQUEST = 200 * 1024 # 200KB
print(f"\n--- Fase 2: Tentando alocar bloco grande ({LARGE_REQUEST} bytes) ---")

# Tenta alocar após a fragmentação
start_large, size_large = pool.allocate(LARGE_REQUEST)

if start_large is None:
    print(f"SUCESSO NO CONTRAEXEMPLO: Falha ao alocar {LARGE_REQUEST} bytes devido à fragmentação simulada.")
else:
    print(f"INFO: Alocação grande bem-sucedida (fragmentação não foi o fator limitante neste run).")

# 3. Verificação do Footprint
footprint = pool.get_current_memory_footprint()
print(f"\nConsumo de memória total simulado (incluindo overhead): {footprint} unidades.")

# Verificação de sucesso conceitual: A frag. leva a falha de alocação ou maior overhead
if start_large is None:
    print("VALIDAÇÃO CONCEITUAL: O mecanismo de alocação falhou sob fragmentação, provando que 'memória infinita' é um equívoco.")
else:
    print("VALIDAÇÃO CONCEITUAL: O teste não demonstrou falha de alocação, mas o overhead de metadados foi registrado.")
