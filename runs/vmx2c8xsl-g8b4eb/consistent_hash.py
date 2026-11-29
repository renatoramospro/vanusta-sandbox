import hashlib
import bisect
import random
from collections import defaultdict

# --- Configurações Corrigidas ---
NUM_CHAVES = 100000
NUM_NOS_FISICOS_INICIAL = 10
VIRTUAL_NODES_PER_NODE = 1000  # CORREÇÃO: Aumentado de 100 para 1000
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
        if not self.sorted_keys:
            return None
        
        key_hash = hash_key(key)
        
        # Encontra o primeiro ponto no anel que é >= key_hash
        idx = bisect.bisect_left(self.sorted_keys, key_hash)
        
        # Se for o final do anel, volta para o início (circular)
        if idx == len(self.sorted_keys):
            idx = 0
            
        return self.ring[self.sorted_keys[idx]]

def generate_keys(count):
    """Gera chaves determinísticas usando semente fixa."""
    # Usamos um gerador determinístico baseado em um seed fixo para garantir reprodutibilidade
    rng = random.Random(42) 
    return [f"key_{i}_{rng.randint(1, 1000000)}" for i in range(count)]

def test_distribution(ring, keys, phase_name):
    counts = defaultdict(int)
    for key in keys:
        node_id = ring.get_node(key)
        if node_id:
            counts[node_id] += 1
    
    total_keys = len(keys)
    num_nodes = len(ring.nodes)
    if num_nodes == 0:
        return 0.0, False, counts

    avg_expected = total_keys / num_nodes
    tolerance = 0.10 * avg_expected
    
    # Verifica uniformidade
    is_uniform = all(abs(count - avg_expected) <= tolerance for count in counts.values())
    
    print(f"\n[{phase_name}]")
    print(f"Distribuição Uniforme (±10%): {is_uniform}")
    print(f"Contagem Média Esperada: {avg_expected:.2f}")
    print(f"Contagem por Nó: {dict(counts)}")
    
    return counts, is_uniform, counts

def test_remapping(ring_initial, keys, ring_final):
    keys_remapped = 0
    for key in keys:
        if ring_initial.get_node(key) != ring_final.get_node(key):
            keys_remapped += 1
    
    remapping_percent = (keys_remapped / len(keys)) * 100
    print(f"Porcentagem de Chaves Remapeadas: {remapping_percent:.2f}%")
    return remapping_percent

# --- Execução do Teste ---
print("--- Iniciando Teste de Hashing Consistente (VNodes=1000) ---")
keys = generate_keys(NUM_CHAVES)

# Fase 1: Cluster Inicial (10 Nós)
ring_initial = ConsistentHashRing(VIRTUAL_NODES_PER_NODE)
for i in range(NUM_NOS_FISICOS_INICIAL):
    ring_initial.add_node(f"node_{i}")

_, uniform_initial, counts_initial = test_distribution(ring_initial, keys, "Fase 1: Cluster Inicial (10 Nós)")

# Fase 2: Adicionando Nó node_11 (11 Nós)
ring_final = ConsistentHashRing(VIRTUAL_NODES_PER_NODE)
for i in range(NUM_NOS_FISICOS_INICIAL + 1):
    ring_final.add_node(f"node_{i}")

remapping_percent = test_remapping(ring_initial, keys, ring_final)
crit_remapping_met = remapping_percent < 15.0

# Fase 2: Cluster Final (11 Nós)
_, uniform_final, counts_final = test_distribution(ring_final, keys, "Fase 2: Cluster Final (11 Nós)")

# Ataque ao Equívoco Comum: Hashing Não Determinístico
print("\n--- Ataque ao Equívoco Comum: Hashing Não Determinístico ---")
print("Se a função hash não fosse determinística (ex: dependente de tempo), o teste falharia em reprodutibilidade, pois a posição da chave no anel mudaria a cada execução.")

if crit_remapping_met and uniform_initial and uniform_final:
    print("\n✅ Critérios de Sucesso (Remapeamento < 15% e Uniformidade ±10%) ATENDIDOS.")
else:
    print("\n❌ Critérios de Sucesso NÃO ATENDIDOS.")