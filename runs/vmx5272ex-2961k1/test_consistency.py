import random
import hashlib
import pytest
from typing import List

# --- Simulação do Core Distribuído ---
class Replica:
    """Representa um nó de réplica com um estado interno."""
    def __init__(self, id: int, initial_state: str):
        self.id = id
        self.state = initial_state

    def update_state(self, new_data: str):
        """Simula uma operação de escrita."""
        self.state = new_data

    def get_state_hash(self) -> str:
        """Métrica de divergência: hash do estado."""
        return hashlib.sha256(self.state.encode()).hexdigest()

class DistributedCore:
    """Simula o sistema distribuído com N réplicas."""
    def __init__(self, num_replicas: int, initial_data: str):
        self.replicas: List[Replica] = [Replica(i, initial_data) for i in range(num_replicas)]
        self.num_replicas = num_replicas

    def apply_write(self, data: str, failed_nodes: List[int] = None) -> bool:
        """Tenta aplicar uma escrita, simulando falhas."""
        if failed_nodes is None:
            failed_nodes = []
        
        successful_writes = 0
        for replica in self.replicas:
            if replica.id not in failed_nodes:
                replica.update_state(data)
                successful_writes += 1
        
        # Simula a lógica de Quorum: escrita só é considerada bem-sucedida se atingir Quorum (ex: N/2 + 1)
        quorum_needed = (self.num_replicas // 2) + 1
        return successful_writes >= quorum_needed

    def get_all_hashes(self) -> List[str]:
        """Retorna os hashes de estado de todas as réplicas."""
        return [replica.get_state_hash() for replica in self.replicas]

# --- Definição de Cenários ---
SCENARIOS = {
    "NodeCrash_1": lambda core: core.apply_write("DATA_V2", failed_nodes=[0]),
    "NodeCrash_2": lambda core: core.apply_write("DATA_V2", failed_nodes=[1]),
    "NetworkSplit_1": lambda core: core.apply_write("DATA_V2", failed_nodes=[0, 1]), # Quorum pode falhar
    "NetworkSplit_2": lambda core: core.apply_write("DATA_V2", failed_nodes=[2]),
    "DataCorruption_1": lambda core: core.apply_write("DATA_V2"), # Simula sucesso
    "DataCorruption_2": lambda core: core.apply_write("DATA_V2", failed_nodes=[0, 1, 2]) # Falha total
}

NUM_REPLICAS = 5 # N=5, Quorum = 3
INITIAL_DATA = "DATA_V1"
REQUIRED_SUCCESS_RATE = 0.99
NUM_RUNS = 1000

def run_test_scenario(scenario_func, core: DistributedCore) -> bool:
    """Executa um cenário múltiplas vezes e verifica a consistência."""
    divergence_count = 0
    
    for _ in range(NUM_RUNS):
        # Resetar o estado para garantir que cada run comece do mesmo ponto
        core = DistributedCore(NUM_REPLICAS, INITIAL_DATA)
        
        # Executar a operação de escrita
        scenario_func(core)
        
        # Verificar consistência: todos os hashes devem ser iguais
        hashes = core.get_all_hashes()
        first_hash = hashes[0]
        
        # Divergência ocorre se algum hash for diferente do primeiro
        if not all(h == first_hash for h in hashes):
            divergence_count += 1
            
    success_rate = 1.0 - (divergence_count / NUM_RUNS)
    return success_rate >= REQUIRED_SUCCESS_RATE

# --- Funções de Teste para Pytest ---

@pytest.mark.parametrize("scenario_name, scenario_func", SCENARIOS.items())
def test_consistency_under_failure(scenario_name, scenario_func):
    """Testa a consistência para cada cenário de falha parcial."""
    # Cria um core novo para cada execução de teste (garante isolamento)
    core = DistributedCore(NUM_REPLICAS, INITIAL_DATA)
    
    # Executa a simulação e verifica o critério de sucesso
    passed = run_test_scenario(scenario_func, core)
    
    # Assertiva que deve ser satisfeita para passar o teste
    assert passed, f"Cenário {scenario_name} falhou: Consistência violada em mais de {1-REQUIRED_SUCCESS_RATE:.2%} das {NUM_RUNS} execuções."

# O bloco if __name__ == "__main__": foi removido/substituído pela estrutura pytest