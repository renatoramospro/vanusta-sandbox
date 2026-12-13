import pickle
import os
import random
import time

class Node:
    def __init__(self, is_leaf=False):
        self.is_leaf = is_leaf
        self.keys = []
        self.children = [] # Se folha: valores; se interno: ponteiros para filhos (Node)
        self.next_leaf = None # Ponteiro para próxima folha (serializado via índice ou referência)

class BPlusTree:
    def __init__(self, order=64):
        self.order = order # Grau máximo de filhos por nó interno
        self.root = Node(is_leaf=True)

    def search(self, key):
        current = self.root
        while not current.is_leaf:
            i = 0
            while i < len(current.keys) and key >= current.keys[i]:
                i += 1
            current = current.children[i]
        
        for i, item in enumerate(current.keys):
            if item == key:
                return current.children[i]
        return None

    def range_search(self, start_key, end_key):
        current = self.root
        while not current.is_leaf:
            i = 0
            while i < len(current.keys) and start_key >= current.keys[i]:
                i += 1
            current = current.children[i]
        
        results = []
        while current is not None:
            for i in range(len(current.keys)):
                k = current.keys[i]
                if start_key <= k <= end_key:
                    results.append((k, current.children[i]))
                elif k > end_key:
                    return results
            current = current.next_leaf
        return results

    def insert(self, key, value):
        # Tratamento de duplicata / atualização
        existing = self.search(key)
        if existing is not None:
            # Atualiza o valor se a chave já existe
            current = self.root
            while not current.is_leaf:
                i = 0
                while i < len(current.keys) and key >= current.keys[i]:
                    i += 1
                current = current.children[i]
            for i, item in enumerate(current.keys):
                if item == key:
                    current.children[i] = value
                    return
        
        root = self.root
        if len(root.keys) == self.order - 1:
            new_root = Node(is_leaf=False)
            self.root = new_root
            new_root.children.append(root)
            self._split_child(new_root, 0, root)
            self._insert_non_full(new_root, key, value)
        else:
            self._insert_non_full(root, key, value)

    def _insert_non_full(self, node, key, value):
        if node.is_leaf:
            i = len(node.keys) - 1
            node.keys.append(None)
            node.children.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                node.children[i + 1] = node.children[i]
                i -= 1
            node.keys[i + 1] = key
            node.children[i + 1] = value
        else:
            i = len(node.keys) - 1
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            child = node.children[i]
            if len(child.keys) == self.order - 1:
                self._split_child(node, i, child)
                if key > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], key, value)

    def _split_child(self, parent, i, child):
        order = self.order
        mid = (order - 1) // 2
        new_node = Node(is_leaf=child.is_leaf)
        
        if child.is_leaf:
            new_node.keys = child.keys[mid:]
            new_node.children = child.children[mid:]
            child.keys = child.keys[:mid]
            child.children = child.children[:mid]
            
            new_node.next_leaf = child.next_leaf
            child.next_leaf = new_node
            
            parent.keys.insert(i, new_node.keys[0])
            parent.children.insert(i + 1, new_node)
        else:
            new_node.keys = child.keys[mid + 1:]
            new_node.children = child.children[mid + 1:]
            promoted_key = child.keys[mid]
            
            child.keys = child.keys[:mid]
            child.children = child.children[:mid + 1]
            
            parent.keys.insert(i, promoted_key)
            parent.children.insert(i + 1, new_node)

    def get_height(self):
        h = 0
        curr = self.root
        while not curr.is_leaf:
            h += 1
            curr = curr.children[0]
        return h + 1

    def save_to_disk(self, filepath):
        with open(filepath, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load_from_disk(filepath):
        with open(filepath, "rb") as f:
            return pickle.load(f)

if __name__ == "__main__":
    print("--- 1. Teste de Borda com Árvore Vazia e 1 Elemento ---")
    tree = BPlusTree(order=4)
    assert tree.search(10) is None, "Busca em árvore vazia falhou"
    assert tree.range_search(1, 10) == [], "Range search em árvore vazia falhou"
    
    tree.insert(42, "val_42")
    assert tree.search(42) == "val_42", "Busca em árvore com 1 elemento falhou"
    assert tree.range_search(40, 50) == [(42, "val_42")], "Range search com 1 elemento falhou"

    print("--- 2. Teste Adversarial: Inserção Decrescente (30..1) e Duplicatas ---")
    tree_dec = BPlusTree(order=4)
    for i in range(30, 0, -1):
        tree_dec.insert(i, f"val_{i}")
    
    # Testando atualização (duplicata)
    tree_dec.insert(15, "val_15_updated")
    assert tree_dec.search(15) == "val_15_updated", "Atualização de chave duplicata falhou"
    
    # Validador de next_leaf e encadeamento nas folhas
    dec_range = tree_dec.range_search(10, 15)
    expected_dec = [(10, 'val_10'), (11, 'val_11'), (12, 'val_12'), (13, 'val_13'), (14, 'val_14'), (15, 'val_15_updated')]
    assert dec_range == expected_dec, f"Busca por intervalo em ordem decrescente falhou: {dec_range}"

    print("--- 3. Teste de Persistência e Recuperação em Disco ---")
    db_path = "test_bplus.idx"
    if os.path.exists(db_path):
        os.remove(db_path)
    tree_dec.save_to_disk(db_path)
    
    loaded_tree = BPlusTree.load_from_disk(db_path)
    assert loaded_tree.search(15) == "val_15_updated", "Recuperação de disco falhou na busca pontual"
    assert loaded_tree.range_search(10, 15) == expected_dec, "Recuperação de disco falhou no range search"
    os.remove(db_path)

    print("--- 4. Teste de Escala (10.000 chaves, Altura e Latência) ---")
    # Com order=64, 10.000 chaves mantêm a altura controlada e medimos latência
    scale_tree = BPlusTree(order=64)
    keys_scale = list(range(1, 10001))
    random.seed(42)
    random.shuffle(keys_scale)
    
    start_time = time.time()
    for k in keys_scale:
        scale_tree.insert(k, f"v_{k}")
    insert_duration = time.time() - start_time
    
    height = scale_tree.get_height()
    print(f"Inseridas 10.000 chaves. Altura da árvore (order=64): {height}")
    # Com ordem 64, 10k chaves resultam em altura pequena (ex: 2 ou 3)
    assert height <= 5, f"Altura {height} violou o critério de sucesso (<= 5)"

    # Medindo latência de 1000 buscas pontuais
    search_queries = random.sample(keys_scale, 1000)
    t_start = time.time()
    for q in search_queries:
        res = scale_tree.search(q)
        assert res == f"v_{q}"
    t_end = time.time()
    
    avg_latency_ms = ((t_end - t_start) / 1000.0) * 1000.0
    print(f"Latência média de busca pontual para 1.000 consultas: {avg_latency_ms:.4f} ms")
    assert avg_latency_ms < 5.0, f"Latência média {avg_latency_ms} ms excede o limite de 5 ms"

    print("Todos os cenários (borda, decrescente, persistência e escala) passaram com sucesso!")