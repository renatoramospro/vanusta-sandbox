class Node:
    def __init__(self, is_leaf=False):
        self.is_leaf = is_leaf
        self.keys = []
        self.children = [] # Ponteiros para filhos (se interno) ou valores/dados (se folha)
        self.next_leaf = None # Ponteiro para próxima folha (essencial para busca por intervalo)

class BPlusTree:
    def __init__(self, order=4):
        # order (m) define o número máximo de filhos em um nó interno (m chaves nos nós internos = m-1 chaves, mas aqui usamos t como grau)
        self.root = Node(is_leaf=True)
        self.order = order

    def search(self, key):
        """Busca pontual por uma chave."""
        current = self.root
        while not current.is_leaf:
            i = 0
            while i < len(current.keys) and key >= current.keys[i]:
                i += 1
            current = current.children[i]
        
        # Na folha, procura a chave exata
        for i, item in enumerate(current.keys):
            if item == key:
                return current.children[i]
        return None

    def range_search(self, start_key, end_key):
        """Busca por intervalo usando o encadeamento de folhas."""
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
        """Insere uma chave e valor na árvore B+."""
        root = self.root
        if len(root.keys) == self.order - 1:
            # Se a raiz está cheia, a árvore cresce em altura
            new_root = Node(is_leaf=False)
            self.root = new_root
            new_root.children.append(root)
            self._split_child(new_root, 0, root)
            self._insert_non_full(new_root, key, value)
        else:
            self._insert_non_full(root, key, value)

    def _insert_non_full(self, node, key, value):
        if node.is_leaf:
            # Insere ordenado na folha
            i = 0
            while i < len(node.keys) and node.keys[i] < key:
                i += 1
            node.keys.insert(i, key)
            node.children.insert(i, value)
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

    def _split_child(self, parent, index, child):
        order = self.order
        mid = (order - 1) // 2
        
        new_node = Node(is_leaf=child.is_leaf)
        
        if child.is_leaf:
            # Na folha, a chave do meio é duplicada (ou promovida, dependendo da variante)
            new_node.keys = child.keys[mid:]
            new_node.children = child.children[mid:]
            child.keys = child.keys[:mid]
            child.children = child.children[:mid]
            
            # Ajusta ponteiros de folhas encadeadas
            new_node.next_leaf = child.next_leaf
            child.next_leaf = new_node
            
            promoted_key = new_node.keys[0]
            parent.keys.insert(index, promoted_key)
            parent.children.insert(index + 1, new_node)
        else:
            # Nó interno
            promoted_key = child.keys[mid]
            new_node.keys = child.keys[mid + 1:]
            new_node.children = child.children[mid + 1:]
            
            child.keys = child.keys[:mid]
            child.children = child.children[:mid + 1]
            
            parent.keys.insert(index, promoted_key)
            parent.children.insert(index + 1, new_node)

if __name__ == "__main__":
    # Teste prático e observável
    tree = BPlusTree(order=4)
    
    # Inserção sequencial para testar resistência ao pior caso de desbalanceamento
    print("Inserindo chaves de 1 a 20 sequencialmente...")
    for i in range(1, 21):
        tree.insert(i, f"val_{i}")
        
    # Verificação de busca pontual
    print(f"Busca pontual chave 15: {tree.search(15)}")
    assert tree.search(15) == "val_15", "Erro na busca pontual!"

    # Verificação de busca por intervalo
    range_res = tree.range_search(5, 10)
    print(f"Busca por intervalo [5, 10]: {range_res}")
    expected = [(5, 'val_5'), (6, 'val_6'), (7, 'val_7'), (8, 'val_8'), (9, 'val_9'), (10, 'val_10')]
    assert range_res == expected, "Erro na busca por intervalo!"

    print("Experimento executado com sucesso e todas as asserções passaram!")