path=hnsw_demo.py
import time
import heapq
import random
import math
import numpy as np

def l2_distance(a, b):
    return float(np.linalg.norm(a - b))

class HNSWNode:
    def __init__(self, idx, vector, level):
        self.idx = idx
        self.vector = vector
        self.level = level
        # neighbors[lvl] é um conjunto de IDs de nós vizinhos na camada lvl
        self.neighbors = {lvl: set() for lvl in range(level + 1)}

class HNSW:
    def __init__(self, dim, M=16, M0=32, ef_construction=64, m_L=1/16.0):
        self.dim = dim
        self.M = M
        self.M0 = M0
        self.ef_construction = ef_construction
        self.m_L = m_L  # Fator de escala para o nível máximo
        
        self.enter_node = None
        self.max_level = -1
        self.nodes = {}  # idx -> HNSWNode

    def _random_level(self):
        # Distribuição exponencial para determinar a camada máxima do nó
        return int(-math.log(random.random()) * self.m_L)

    def _search_layer(self, q, enter_points, ef, level):
        visited = set(enter_points)
        v = list(enter_points)
        
        # Cratas de candidatos (min-heap ordenado por distância)
        C = []
        # W (resultado dinâmico - max-heap ordenado por distância negativa)
        W = []
        
        for ep in enter_points:
            d = l2_distance(q, self.nodes[ep].vector)
            visited.add(ep)
            heapq.heappush(C, (d, ep))
            heapq.heappush(W, (-d, ep))
            
        while C:
            current_d, current_node = heapq.heappop(C)
            worst_w_d, _ = W[0]
            worst_w_d = -worst_w_d
            
            if current_d > worst_w_d:
                break
                
            for neighbor in self.nodes[current_node].neighbors[level]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    d = l2_distance(q, self.nodes[neighbor].vector)
                    
                    worst_w_d, _ = W[0]
                    worst_w_d = -worst_w_d
                    
                    if d < worst_w_d or len(W) < ef:
                        heapq.heappush(C, (d, neighbor))
                        heapq.heappush(W, (-d, neighbor))
                        if len(W) > ef:
                            heapq.heappop(W)
                            
        return [( -d, node) for d, node in W]

    def insert(self, idx, vector):
        level = self._random_level()
        new_node = HNSWNode(idx, vector, level)
        self.nodes[idx] = new_node
        
        if self.enter_node is None:
            self.enter_node = idx
            self.max_level = level
            return
            
        curr_obj = self.enter_node
        max_lvl = self.max_level
        
        # Fase 1: Descer das camadas superiores até o nível do novo nó + 1
        curr_dist = l2_distance(vector, self.nodes[curr_obj].vector)
        
        for lvl in range(max_lvl, level, -1):
            changed = True
            while changed:
                changed = False
                for neighbor in self.nodes[curr_obj].neighbors[lvl]:
                    d = l2_distance(vector, self.nodes[neighbor].vector)
                    if d < curr_dist:
                        curr_dist = d
                        curr_obj = neighbor
                        changed = True
                        
        # Fase 2: Inserir em cada camada de 'level' até 0
        ep = [curr_obj]
        for lvl in range(min(level, max_lvl), -1, -1):
            w = self._search_layer(vector, ep, self.ef_construction, lvl)
            neighbors = [node for _, node in w]
            
            # Conectar vizinhos bidirecionalmente
            m_limit = self.M0 if lvl == 0 else self.M
            for neighbor in neighbors:
                new_node.neighbors[lvl].add(neighbor)
                self.nodes[neighbor].neighbors[lvl].add(idx)
                
                # Podagem se exceder M
                if len(self.nodes[neighbor].neighbors[lvl]) > m_limit:
                    # Heurística simples de poda mantendo os mais próximos
                    nbrs = list(self.nodes[neighbor].neighbors[lvl])
                    nbrs.sort(key=lambda n: l2_distance(self.nodes[n].vector, self.nodes[neighbor].vector))
                    self.nodes[neighbor].neighbors[lvl] = set(nbrs[:m_limit])
                    
            ep = neighbors
            
        if level > self.max_level:
            self.max_level = level
            self.enter_node = idx

    def knn_search(self, q, k, ef_search):
        if self.enter_node is None:
            return []
            
        curr_obj = self.enter_node
        curr_dist = l2_distance(q, self.nodes[curr_obj].vector)
        
        # Descer das camadas superiores até a camada 0
        for lvl in range(self.max_level, 0, -1):
            changed = True
            while changed:
                changed = False
                for neighbor in self.nodes[curr_obj].neighbors[lvl]:
                    d = l2_distance(q, self.nodes[neighbor].vector)
                    if d < curr_dist:
                        curr_dist = d
                        curr_obj = neighbor
                        changed = True
                        
        # Busca na camada 0 com ef_search
        w = self._search_layer(q, [curr_obj], max(ef_search, k), 0)
        w.sort(key=lambda x: x[0]) # Ordenar por menor distância
        
        return [(node, dist) for dist, node in w[:k]]

# --- Teste e Validação contra Busca Exaustiva ---
if __name__ == "__main__":
    print("Iniciando teste de validação HNSW...")
    random.seed(42)
    np.random.seed(42)
    
    # Gerar base sintética reduzida para testes rápidos e determinísticos
    dim = 32
    num_vectors = 2000
    k = 10
    
    data = np.random.rand(num_vectors, dim).astype(np.float32)
    
    hnsw = HNSW(dim=dim, M=16, ef_construction=50)
    
    print(f"Inserindo {num_vectors} vetores incrementalmente...")
    start_time = time.time()
    for i, vec in enumerate(data):
        hnsw.insert(i, vec)
    print(f"Inserção concluída em {time.time() - start_time:.2f} segundos.")
    
    # Queries de teste
    num_queries = 50
    queries = np.random.rand(num_queries, dim).astype(np.float32)
    
    recall_sum = 0.0
    latencies = []
    
    for q in queries:
        # Busca exaustiva (Ground Truth)
        t0 = time.time()
        exhaustive_dists = [(l2_distance(q, data[i]), i) for i in range(num_vectors)]
        exhaustive_dists.sort(key=lambda x: x[0])
        gt = set(idx for _, idx in exhaustive_dists[:k])
        
        # Busca HNSW
        t_start = time.time()
        hnsw_results = hnsw.knn_search(q, k=k, ef_search=50)
        t_end = time.time()
        
        latencies.append((t_end - t_start) * 1000) # ms
        
        hnsw_set = set(node for node, _ in hnsw_results)
        intersection = len(gt.intersection(hnsw_set))
        recall_sum += intersection / k
        
    mean_recall = recall_sum / num_queries
    p95_latency = np.percentile(latencies, 95)
    
    print(f"Resultados de Avaliação:")
    print(f" - Recall@{k}: {mean_recall:.4f}")
    print(f" - Latência p95: {p95_latency:.2f} ms")
    
    assert mean_recall >= 0.85, f"Recall abaixo do esperado: {mean_recall}"
    print("Experimento executado com sucesso e critério validado!")