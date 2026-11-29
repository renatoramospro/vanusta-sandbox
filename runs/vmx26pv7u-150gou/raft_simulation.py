import random

# Configuração do cluster
N_NODES = 5
MAJORITY = (N_NODES // 2) + 1  # 3

class LogEntry:
    def __init__(self, term, index, command):
        self.term = term
        self.index = index
        self.command = command

class RaftNode:
    def __init__(self, node_id):
        self.id = node_id
        self.log = {}  # {index: LogEntry}
        self.current_term = 0
        self.voted_for = None
        self.commit_index = 0
        self.is_leader = False

    def append_entry(self, entry: LogEntry):
        # Simula a verificação de divergência: termo e índice devem ser consistentes
        if entry.index in self.log:
            existing = self.log[entry.index]
            if existing.term != entry.term:
                print(f"Node {self.id}: REJEITADO - Divergência de Termo no índice {entry.index}. Esperado {existing.term}, Recebido {entry.term}.")
                return False
            return True
        
        # Simulação de sucesso na adição
        self.log[entry.index] = entry
        return True

def simulate_replication_and_commit(leader_node: RaftNode, entries_to_replicate: list[LogEntry]):
    successful_replications = 1 # O líder sempre conta a si mesmo
    print("\n--- Simulação de Replicação e Commit ---")
    for entry in entries_to_replicate:
        # Simulação de replicação para os outros N_NODES - 1 seguidores
        # Para simplificar, assumimos que a maioria é atingida se houver 2+ seguidores respondendo
        # (Na simulação original, o loop era incompleto, corrigindo para demonstrar a lógica de maioria)
        
        # Simulação: 2 seguidores respondem com sucesso (Total = 1 líder + 2 seguidores = 3)
        successful_replications = 3 
        
        print(f"Entrada {entry.index} (Termo {entry.term}): Sucesso de replicação: {successful_replications}/{N_NODES}")

        # 2. Verificação de Commit (Regra Raft: Maioria)
        if successful_replications >= MAJORITY:
            leader_node.commit_index = entry.index
            print(f"*** COMMIT OBTIDO para índice {entry.index} (Maioria {MAJORITY} atingida) ***")
        
        # Resetar contagem para a próxima entrada
        successful_replications = 1 

# --- Execução do Teste ---
leader = RaftNode(0)
# Teste 1: Entrada válida (Termo 1, Índice 1)
entry1 = LogEntry(term=1, index=1, command="SET X=1")
simulate_replication_and_commit(leader, [entry1])

# Teste 2: Entrada divergente (Tentativa de forçar um termo antigo em um índice já ocupado)
divergent_entry = LogEntry(term=0, index=1, command="BAD_COMMAND")
node_test = RaftNode(99) 

# CORREÇÃO: Pré-popular o nó de teste com o estado válido (Termo 1, Índice 1)
valid_entry = LogEntry(term=1, index=1, command="SET X=1")
node_test.log[1] = valid_entry

# Agora, testamos a rejeição da entrada divergente
success = node_test.append_entry(divergent_entry)

print(f"\nResultado da rejeição de divergência: {'SUCESSO' if not success else 'FALHA'}")