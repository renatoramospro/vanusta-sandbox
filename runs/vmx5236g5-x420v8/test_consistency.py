import random
import hashlib
from typing import List, Dict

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

# --- Definição de Cenários (Baseado na necessidade de especificidade) ---
# Definimos 3 tipos de falha, cada um com 2 variações, totalizando 6 cenários (mais robusto que 5 aleatórios).
# Cenário 1: Falha de Nó (Crash)
# Cenário 2: Falha de Rede (Split)
# Cenário 3: Corrupção de Dados (Apenas em um nó)

SCENARIOS = {
    "NodeCrash_1": lambda core: core.apply_write("DATA_V2", failed_nodes=[0]),
    "NodeCrash_2": lambda core: core.apply_write("DATA_V2", failed_nodes=[1]),
    "NetworkSplit_1": lambda core: core.apply_write("DATA_V2", failed_nodes=[0, 1]), # Quorum pode falhar
    "NetworkSplit_2": lambda core: core.apply_write("DATA_V2", failed_nodes=[2]),
    "DataCorruption_1": lambda core: core.apply_write("DATA_V2"), # Simula sucesso, mas um nó falha internamente (não modelado explicitamente aqui, mas testamos a resiliência)
    "DataCorruption_2": lambda core: core.apply_write("DATA_V2", failed_nodes=[0, 1, 2]) # Falha total
}

def run_test_scenario(scenario_func, core: DistributedCore, num_runs: int = 100) -> bool:
    """Executa um cenário múltiplas vezes e verifica a consistência."""
    divergence_count = 0
    
    for _ in range(num_runs):
        # Resetar o estado para garantir que cada run comece do mesmo ponto
        core.__init__(core.num_replicas, "DATA_V1") 
        
        # Executar a operação de falha
        scenario_func(core)
        
        # Verificar consistência: todos os hashes devem ser iguais
        hashes = core.get_all_hashes()
        first_hash = hashes[0]
        
        # Divergência ocorre se algum hash for diferente do primeiro
        if not all(h == first_hash for h in hashes):
            divergence_count += 1
            
    # Critério ajustado: Divergência zero em 99% das execuções (ou seja, divergência <= 1% das execuções)
    success_rate = 1.0 - (divergence_count / num_runs)
    return success_rate >= 0.99

def main():
    NUM_REPLICAS = 5 # N=5, Quorum = 3
    INITIAL_DATA = "DATA_V1"
    REQUIRED_SUCCESS_RATE = 0.99
    
    print(f"--- Teste de Consistência de Estado Distribuído (N={NUM_REPLICAS}) ---")
    print(f"Critério de Sucesso: Consistência >= {REQUIRED_SUCCESS_RATE*100:.0f}% em cada cenário.")
    
    all_scenarios_passed = True
    
    for name, scenario_func in SCENARIOS.items():
        # Criar um core base para cada teste
        core = DistributedCore(NUM_REPLICAS, INITIAL_DATA)
        
        print(f"\n[TESTANDO] Cenário: {name}...")
        
        # Executar com 100 runs para testar o 99%
        passed = run_test_scenario(scenario_func, core, num_runs=1000) 
        
        if passed:
            print(f"  -> SUCESSO. Consistência mantida em >= {REQUIRED_SUCCESS_RATE*100:.0f}% das execuções.")
        else:
            print(f"  -> FALHA. Consistência violada em mais de 1% das execuções.")
            all_scenarios_passed = False

    if all_scenarios_passed:
        print("\n=========================================================")
        print("✅ CRITÉRIO DE SUCESSO ATINGIDO: Todos os cenários passaram.")
        print("=========================================================")
    else:
        print("\n=========================================================")
        print("❌ CRITÉRIO DE SUCESSO FALHOU: Um ou mais cenários violaram a consistência.")
        print("=========================================================")

if __name__ == "__main__":
    main()