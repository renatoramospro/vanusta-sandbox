import hashlib
import bisect
import random
from collections import defaultdict

# --- Configurações Reforçadas ---
NUM_CHAVES = 100000
NUM_NOS_FISICOS_INICIAL = 10
VIRTUAL_NODES_PER_NODE = 100
HASH_SPACE_SIZE = 2**160  # Tamanho do espaço de hash SHA1

# Função hash determinística
def hash_key(key):
    """Retorna um inteiro representando a posição do hash no anel."""
    return int(hashlib.sha1(key.encode('utf-8')).hexdigest(), 16) % HASH_SPACE_SIZE

class ConsistentHashRing:
    def __init__(self, num_vnodes):
        self.ring = {}  # {hash_value: physical_node_id}
        self.sorted_keys = []
        self.nodes = set()
        self.num_vnodes = num_vnodes

    def add_node(self, node_id):
        if node_id in self.nodes:
            return
        self.nodes.add(node_id)
        for i in range(self.num_vnodes):
            vnode_key = f"{node_id}#{i}"
            h = hash_key(vnode_key)
            self.ring[h] = node_id
            bisect.insort(self.sorted_keys, h)

    def remove_node(self, node_id):
        if node_id not in self.nodes:
            return
        self.nodes.remove(node_id)
        keys_to_remove = [h for h, nid in self.ring.items() if nid == node_id]
        for h in keys_to_remove:
            del self.ring[h]
            self.sorted_keys.remove(h)

    def get_node(self, key):
        if not self.ring:
            return None
        h = hash_key(key)
        # Encontra o primeiro nó no anel que é >= h (wrap around se for o primeiro)
        idx = bisect.bisect_left(self.sorted_keys, h)
        if idx == len(self.sorted_keys):
            idx = 0  # Wrap around
        return self.ring[self.sorted_keys[idx]]

def generate_keys():
    """Gera um conjunto determinístico de chaves."""
    return [f"key_{i}_{random.randint(0, 10000)}" for i in range(NUM_CHAVES)]

def test_distribution(ring, keys):
    """Calcula a distribuição de chaves entre os nós."""
    node_counts = defaultdict(int)
    for key in keys:
        node_id = ring.get_node(key)
        if node_id:
            node_counts[node_id] += 1
    
    total_nodes = len(ring.nodes)
    if total_nodes == 0:
        return {}, 0
        
    avg_count = NUM_CHAVES / total_nodes
    
    # Verifica uniformidade (±10% da média)
    min_allowed = avg_count * 0.9
    max_allowed = avg_count * 1.1
    
    is_uniform = all(min_allowed <= count <= max_allowed for count in node_counts.values())
    
    return node_counts, is_uniform

def test_remapping(ring_initial, ring_final, keys):
    """Calcula a porcentagem de chaves remapeadas."""
    initial_mapping = {}
    for key in keys:
        initial_mapping[key] = ring_initial.get_node(key)
    
    remapped_count = 0
    for key in keys:
        if ring_final.get_node(key) != initial_mapping[key]:
            remapped_count += 1
            
    remapping_percentage = (remapped_count / NUM_CHAVES) * 100
    return remapping_percentage

# --- Execução do Teste ---
print("--- Iniciando Teste de Hashing Consistente ---")

# 1. Inicialização do Cluster (10 nós)
ring_initial = ConsistentHashRing(VIRTUAL_NODES_PER_NODE)
initial_nodes = [f"node_{i}" for i in range(NUM_NOS_FISICOS_INICIAL)]
for node_id in initial_nodes:
    ring_initial.add_node(node_id)

# 2. Geração de Chaves Determinística
# Nota: Para garantir reprodutibilidade estrita, a geração de chaves deve ser controlada.
# Usamos uma semente fixa para a geração sintética, embora o hash seja determinístico.
random.seed(42) 
keys = generate_keys()
print(f"Geradas {NUM_CHAVES} chaves determinísticas.")

# 3. Teste de Distribuição Inicial
counts_initial, uniform_initial = test_distribution(ring_initial, keys)
print("\n[Fase 1: Cluster Inicial (10 Nós)]")
print(f"Distribuição Uniforme (±10%): {uniform_initial}")
print(f"Contagem Média Esperada: {NUM_CHAVES / NUM_NOS_FISICOS_INICIAL:.0f}")
print(f"Contagem por Nó: {dict(counts_initial)}")


# 4. Simulação de Evento: Adição de 1 Nó (11 nós)
new_node_id = "node_11"
ring_final = ConsistentHashRing(VIRTUAL_NODES_PER_NODE)
# Copia o estado inicial para o final para medir remapeamento
ring_final.ring = ring_initial.ring.copy()
ring_final.sorted_keys = ring_initial.sorted_keys[:]
ring_final.nodes = ring_initial.nodes.copy()

ring_final.add_node(new_node_id)
print(f"\n[Fase 2: Adicionando Nó {new_node_id} (11 Nós)]")

# 5. Teste de Remapeamento
remapping_percent = test_remapping(ring_initial, ring_final, keys)
print(f"Porcentagem de Chaves Remapeadas: {remapping_percent:.2f}%")
print(f"Critério de Sucesso (Remapeamento < 15%): {remapping_percent < 15.0}")

# 6. Teste de Distribuição Final
counts_final, uniform_final = test_distribution(ring_final, keys)
print("\n[Fase 2: Cluster Final (11 Nós)]")
print(f"Distribuição Uniforme (±10%): {uniform_final}")
print(f"Contagem Média Esperada: {NUM_CHAVES / (NUM_NOS_FISICOS_INICIAL + 1):.0f}")
print(f"Contagem por Nó: {dict(counts_final)}")

# 7. Ataque ao Equívoco Comum: Falha de Hashing Não Determinístico
print("\n--- Ataque ao Equívoco Comum: Hashing Não Determinístico ---")
# Simulação de um hash que muda com a execução (ex: usando time.time() como semente)
def non_deterministic_hash(key):
    # Simula um hash que não é determinístico
    return hash(key) % HASH_SPACE_SIZE 

# Se usássemos non_deterministic_hash, o resultado de test_distribution seria diferente
# em cada execução, violando o critério de reprodutibilidade.
# Exemplo de falha: Se rodar o teste duas vezes, a contagem de chaves por nó
# (counts_initial) não seria idêntica, falhando o requisito de teste reproduzível.
print("Se a função hash não fosse determinística (ex: dependente de tempo), o teste falharia em reprodutibilidade, pois a posição da chave no anel mudaria a cada execução.")

if remapping_percent < 15.0 and uniform_final:
    print("\n✅ Critérios de Sucesso (Remapeamento < 15% e Uniformidade ±10%) ATENDIDOS.")
else:
    print("\n❌ Critérios de Sucesso NÃO ATENDIDOS.")