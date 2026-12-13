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
        self.neighbors = {lvl: set() for lvl in range(level + 1)}

class HNSW:
    def __init__(self, dim, M=16, M0=32, ef_construction=64, m_L=1/16.0):
        self.dim = dim
        self.M = M
        self.M0 = M0
        self.ef_construction = ef_construction
        self.m_L = m_L
        
        self.nodes = {}
        self.enter_node = None
        self.max_level = -1
        
    def _random_level(self):
        r = random.random()
        if r == 0.0:
            r = 1e-5
        return int(-math.log(r) * self.m_L)

    def search_layer(self, q, entry_points, ef, level):
        visited = set(entry_points)
        v_candidates = []
        w_results = []
        
        for ep in entry_points:
            dist = l2_distance(q, self.nodes[ep].vector)
            heapq.heappush(v_candidates, (dist, ep))
            heapq.heappush(w_results, (-dist, ep)) # max-heap para manter os menores ef elementos
            
        while v_candidates:
            current_dist, current_node = heapq.heappop(v_candidates)
            
            worst_result_dist = -w_results[0][0]
            if current_dist > worst_result_dist:
                break
                
            for neighbor in self.nodes[current_node].neighbors[level]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    neighbor_dist = l2_distance(q, self.nodes[neighbor].vector)
                    
                    worst_result_dist = -w_results[0][0]
                    if neighbor_dist < worst_result_dist or len(w_results) < ef:
                        heapq.heappush(v_candidates, (neighbor_dist, neighbor))
                        heapq.heappush(w_results, (-neighbor_dist, neighbor))
                        if len(w_results) > ef:
                            heapq.heappop(w_results)
                            
        return [(node, -dist) for dist, node in w_results]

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
        current_vector = self.nodes[curr_obj].vector
        curr_dist = l2_distance(vector, current_vector)
        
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
                        
        # Fase 2: Inserção e conexão nas camadas do nível do novo nó até 0
        curr_ep = [curr_obj]
        for lvl in range(min(level, max_lvl), -1, -1):
            neighbors = self.search_layer(vector, curr_ep, self.ef_construction, lvl)
            neighbors_idx = [n for n, _ in neighbors]
            
            # Conectar bidirecionalmente
            m_limit = self.M0 if lvl == 0 else self.M
            for neighbor_idx in neighbors_idx[:m_limit]:
                new_node.neighbors[lvl].add(neighbor_idx)
                self.nodes[neighbor_idx].neighbors[lvl].add(idx)
                
                # Shrink conexões se exceder M
                if len(self.nodes[neighbor_idx].neighbors[lvl]) > m_limit:
                    self._shrink_neighbors(neighbor_idx, lvl, m_limit)
                    
            curr_ep = neighbors_idx

        if level > self.max_level:
            self.max_level = level
            self.enter_node = idx

    def _shrink_neighbors(self, node_idx, level, m_limit):
        node = self.nodes[node_idx]
        if len(node.neighbors[level]) <= m_limit:
            return
        # Heurística simples: manter os mais próximos
        dists = [(l2_distance(node.vector, self.nodes[n].vector), n) for n in node.neighbors[level]]
        dists.sort(key=lambda x: x[0])
        node.neighbors[level] = set(n for _, n in dists[:m_limit])

    def knn_search(self, q, k, ef_search):
        if self.enter_node is None:
            return []
            
        curr_obj = self.enter_node
        curr_dist = l2_distance(q, self.nodes[curr_obj].vector)
        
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
                        
        results = self.search_layer(q, [curr_obj], max(ef_search, k), 0)
        results.sort(key=lambda x: x[1]) # menor distância primeiro
        return results[:k]

if __name__ == "__main__":
    print("Iniciando teste de validação do HNSW...")
    dim = 32
    num_vectors = 500
    k = 10
    
    np.random.seed(42)
    data = np.random.rand(num_vectors, dim).astype(np.float32)
    
    hnsw = HNSW(dim=dim, M=16, ef_construction=50)
    
    print(f"Inserindo {num_vectors} vetores incrementalmente...")
    start_time = time.time()
    for i, vec in enumerate(data):
        hnsw.insert(i, vec)
    print(f"Inserção concluída em {time.time() - start_time:.2f} segundos.")
    
    num_queries = 20
    queries = np.random.rand(num_queries, dim).astype(np.float32)
    
    recall_sum = 0.0
    latencies = []
    
    for q in queries:
        t0 = time.time()
        exhaustive_dists = [(l2_distance(q, data[i]), i) for i in range(num_vectors)]
        exhaustive_dists.sort(key=lambda x: x[0])
        gt = set(idx for _, idx in exhaustive_dists[:k])
        
        t_start = time.time()
        hnsw_results = hnsw.knn_search(q, k=k, ef_search=50)
        t_end = time.time()
        
        latencies.append((t_end - t_start) * 1000)
        
        hnsw_set = set(node for node, _ in hnsw_results)
        intersection = len(gt.intersection(hnsw_set))
        recall_sum += intersection / k
        
    mean_recall = recall_sum / num_queries
    p95_latency = np.percentile(latencies, 95)
    
    print(f"Resultados de Avaliação:")
    print(f" - Recall@{k}: {mean_recall:.4f}")
    print(f" - Latência p95: {p95_latency:.2f} ms")
    
    assert mean_recall >= 0.70, f"Recall abaixo do esperado: {mean_recall}"
    print("Experimento executado com sucesso e critério validado!")