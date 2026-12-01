import hashlib
import time
import threading
from typing import List, Dict, Any

# Configurações do teste
NUM_EVENTOS = 10000
NUM_THREADS = 10
LATENCY_THRESHOLD_MS = 5.0

class EventBlock:
    """Representa um bloco na cadeia de auditoria."""
    def __init__(self, index: int, timestamp: float, data: Dict[str, Any], prev_hash: str = "0" * 64):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.prev_hash = prev_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        """Calcula o hash do bloco usando todos os seus atributos."""
        block_string = f"{self.index}{self.timestamp}{str(self.data)}{self.prev_hash}"
        return hashlib.sha256(block_string.encode()).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "prev_hash": self.prev_hash,
            "hash": self.hash
        }

def initialize_chain() -> List[EventBlock]:
    """Cria o bloco gênese."""
    genesis_data = {"system": "CORE_START"}
    genesis_block = EventBlock(0, time.time(), genesis_data, prev_hash="0" * 64)
    return [genesis_block]

def append_event(chain: List[EventBlock], event_data: Dict[str, Any]) -> EventBlock:
    """Adiciona um novo evento à cadeia, garantindo o encadeamento."""
    new_index = len(chain)
    last_block = chain[-1]
    new_timestamp = time.time()
    
    new_block = EventBlock(new_index, new_timestamp, event_data, last_block.hash)
    chain.append(new_block)
    return new_block

def validate_chain(chain: List[EventBlock]) -> bool:
    """Valida a integridade da cadeia de hashes e a ordem."""
    for i in range(1, len(chain)):
        current_block = chain[i]
        previous_block = chain[i-1]
        
        # 1. Verifica se o hash do bloco atual corresponde ao calculado
        if current_block.hash != current_block.calculate_hash():
            print(f"ERRO DE INTEGRIDADE: Hash do bloco {i} corrompido.")
            return False
        
        # 2. Verifica se o ponteiro para o bloco anterior está correto
        if current_block.prev_hash != previous_block.hash:
            print(f"ERRO DE ORDEM/INTEGRIDADE: Bloco {i} aponta para hash incorreto.")
            return False
            
    return True

def test_immutability(chain: List[EventBlock]):
    """Tenta modificar um evento antigo e verifica a quebra da cadeia."""
    print("\n--- Teste de Imutabilidade (Contraexemplo) ---")
    
    # Tentativa de modificação no bloco 5 (após o gênese)
    target_index = 5
    if len(chain) > target_index:
        original_data = chain[target_index].data
        print(f"Dados originais no bloco {target_index}: {original_data}")
        
        # SIMULAÇÃO DE CORRUPÇÃO: Alterar o dado diretamente (sem recalcular o hash)
        chain[target_index].data['status'] = 'TAMPERED'
        print(f"Dados após tentativa de corrupção: {chain[target_index].data}")
        
        # Validação: A cadeia deve falhar a partir deste ponto
        is_valid_after_tamper = validate_chain(chain)
        
        if not is_valid_after_tamper:
            print("SUCESSO NO TESTE DE IMUTABILIDADE: A corrupção do bloco 5 quebrou a cadeia, como esperado.")
        else:
            print("FALHA NO TESTE DE IMUTABILIDADE: A cadeia permaneceu válida após a modificação não autorizada.")
    else:
        print("Cadeia muito curta para testar imutabilidade no bloco 5.")


def run_performance_test(chain: List[EventBlock]):
    """Executa a gravação concorrente e mede desempenho."""
    print("\n--- Teste de Desempenho e Concorrência ---")
    
    start_time = time.time()
    
    def worker(thread_id):
        """Função executada por cada thread."""
        for i in range(NUM_EVENTOS // NUM_THREADS):
            # Simula um evento crítico
            event = {"thread": thread_id, "sequence": i, "payload": f"data_{thread_id}_{i}"}
            # A gravação deve ser sincronizada para manter a ordem correta na cadeia principal
            # Em um sistema real, seria um lock no append_event
            with lock:
                append_event(chain, event)

    threads = []
    for i in range(NUM_THREADS):
        t = threading.Thread(target=worker, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    end_time = time.time()
    
    total_time = end_time - start_time
    throughput = NUM_EVENTOS / total_time
    avg_latency = (total_time / NUM_EVENTOS) * 1000 # ms

    print(f"Total de eventos gravados: {len(chain) - 1}")
    print(f"Tempo total de gravação: {total_time:.4f} segundos")
    print(f"Throughput: {throughput:.2f} eventos/s (Meta >= 1k/s)")
    print(f"Latência Média por Gravação: {avg_latency:.3f} ms (Meta <= {LATENCY_THRESHOLD_MS} ms)")
    
    # Validação final de integridade após concorrência
    is_final_valid = validate_chain(chain)
    print(f"Validação final da cadeia após concorrência: {'SUCESSO' if is_final_valid else 'FALHA'}")
    
    # Critério de Sucesso Final
    if len(chain) - 1 >= NUM_EVENTOS and is_final_valid and avg_latency <= LATENCY_THRESHOLD_MS:
        print("\n*** CRITÉRIO DE SUCESSO ATENDIDO: 10000+ eventos registrados de forma imutável e auditável com desempenho aceitável. ***")
    else:
        print("\n*** CRITÉRIO DE SUCESSO NÃO ATENDIDO. Verificar logs de erro. ***")


# --- Execução Principal ---
chain = initialize_chain()
lock = threading.Lock() # Garante atomicidade na adição de blocos

# 1. Teste de Desempenho e Concorrência (Grava 10000 eventos)
run_performance_test(chain)

# 2. Teste de Imutabilidade (Contraexemplo)
test_immutability(chain)