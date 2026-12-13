import time
import heapq
import random
import math

def l2_distance(a, b):
    # Distância Euclidiana em Python puro usando listas/tuplas
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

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
                            
        return [(node, -d) for d, node in w_results]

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
        
        # Fase 1: navegação das camadas superiores até o nível do novo nó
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
                        
        # Fase 2: inserção e conexão nas camadas do nível do nó até 0
        current_ep = [curr_obj]
        for lvl in range(min(max_lvl, level), -1, -1):
            ef = self.ef_construction
            neighbors = self.search_layer(vector, current_ep, ef, lvl)
            
            # Seleciona M vizinhos mais próximos simples
            neighbors.sort(key=lambda x: x[1])
            selected_neighbors = [n for n, _ in neighbors[:self.M]]
            
            for neighbor in selected_neighbors:
                self.nodes[idx].neighbors[lvl].add(neighbor)
                self.nodes[neighbor].neighbors[lvl].add(idx)
                
                # Bi-direcional e poda se exceder M conexões
                if len(self.nodes[neighbor].neighbors[lvl]) > (self.M0 if lvl == 0 else self.M):
                    # poda simples mantendo os M mais próximos
                    n_dists = [(nn, l2_distance(self.nodes[neighbor].vector, self.nodes[nn].vector)) 
                               for nn in self.nodes[neighbor].neighbors[lvl]]
                    n_dists.sort(key=lambda x: x[1])
                    self.nodes[neighbor].neighbors[lvl] = set(nn for nn, _ in n_dists[:(self.M0 if lvl == 0 else self.M)])
                    
            current_ep = [n for n, _ in neighbors]
            
        if level > self.max_level:
            self.max_level = level
            self.enter_node = idx

    def knn_search(self, q, k=10, ef_search=50):
        # Tratamento de caso de borda: índice vazio
        if self.enter_node is None:
            return []
            
        # Tratamento de caso de borda: efSearch menor que k
        ef = max(ef_search, k)
        
        curr_obj = self.enter_node
        curr_dist = l2_distance(q, self.nodes[curr_obj].vector)
        
        # Descer das camadas superiores até o topo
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
                        
        # Busca exaustiva/aproximada na camada 0
        results = self.search_layer(q, [curr_obj], ef, 0)
        results.sort(key=lambda x: x[1])
        
        # Tratamento de caso de borda: k > n (retorna min(k, n))
        return results[:k]

if __name__ == "__main__":
    print("Iniciando validação do HNSW em Python puro...")
    dim = 128
    num_vectors = 1000
    k = 10
    
    # Gerador determinístico sem numpy
    random.seed(42)
    data = [[random.random() for _ in range(dim)] for _ in range(num_vectors)]
    
    hnsw = HNSW(dim=dim, M=16, ef_construction=64)
    
    print(f"Inserindo {num_vectors} vetores de {dim} dimensões incrementalmente...")
    start_time = time.time()
    for i, vec in enumerate(data):
        hnsw.insert(i, vec)
    print(f"Inserção concluída em {time.time() - start_time:.2f} segundos.")
    
    # Teste de Casos de Borda explicitamente solicitados pelo Testador
    print("Testando casos de borda...")
    empty_hnsw = HNSW(dim=dim)
    assert empty_hnsw.knn_search([0.0]*dim, k=5) == [], "Erro: Índice vazio deve retornar lista vazia."
    
    small_hnsw = HNSW(dim=dim)
    small_hnsw.insert(0, [1.0]*dim)
    assert len(small_hnsw.knn_search([0.0]*dim, k=5)) == 1, "Erro: k > n deve retornar n resultados."
    print("Casos de borda validados com sucesso!")
    
    # Validação de Recall e Latência
    num_queries = 50
    queries = [[random.random() for _ in range(dim)] for _ in range(num_queries)]
    
    recall_sum = 0.0
    latencies = []
    
    for q in queries:
        # Busca exaustiva (ground truth)
        t0 = time.time()
        exhaustive_dists = [(l2_distance(q, data[i]), i) for i in range(num_vectors)]
        exhaustive_dists.sort(key=lambda x: x[0])
        gt = set(idx for _, idx in exhaustive_dists[:k])
        
        # Busca HNSW
        t_start = time.time()
        hnsw_results = hnsw.knn_search(q, k=k, ef_search=100)
        t_end = time.time()
        
        latencies.append((t_end - t_start) * 1000)
        
        hnsw_set = set(node for node, _ in hnsw_results)
        intersection = len(gt.intersection(hnsw_set))
        recall_sum += intersection / k
        
    mean_recall = recall_sum / num_queries
    latencies.sort()
    p95_idx = int(0.95 * len(latencies))
    p95_latency = latencies[p95_idx]
    
    print(f"Resultados de Avaliação:")
    print(f" - Recall@{k}: {mean_recall:.4f}")
    print(f" - Latência p95: {p95_latency:.2f} ms")
    
    assert mean_recall >= 0.85, f"Recall abaixo do esperado: {mean_recall}"
    print("Experimento executado com sucesso e critério validado!")