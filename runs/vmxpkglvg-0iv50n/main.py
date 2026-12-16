import collections

class BasicBlock:
    def __init__(self, id):
        self.id = id
        self.count = 0
        self.executed = False

    def instrument(self):
        # Simula a inserção de um contador no início do bloco
        self.count += 1
        self.executed = True

def run_program():
    # Representação simplificada de um CFG
    # Bloco 0 (Entrada) -> Bloco 1 (If) -> Bloco 2 (True) ou Bloco 3 (False)
    blocks = {i: BasicBlock(i) for i in range(4)}
    
    # Execução simulada: Caminho 0 -> 1 -> 3
    path = [0, 1, 3]
    for block_id in path:
        blocks[block_id].instrument()
    
    return blocks

def report_coverage(blocks):
    total = len(blocks)
    covered = sum(1 for b in blocks.values() if b.executed)
    print(f"Cobertura: {(covered/total)*100}%")
    for b in blocks.values():
        print(f"Bloco {b.id}: Executado {b.count} vezes")

if __name__ == "__main__":
    blocks = run_program()
    report_coverage(blocks)