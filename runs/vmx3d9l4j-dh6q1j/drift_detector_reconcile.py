import time
from typing import Dict, Any, Tuple

# --- Simulação de Componentes Reais com Estado de Reconciliação ---
class MockK8sClientReconcile:
    def __init__(self, initial_state: Dict[str, Any]):
        self.state = initial_state
        self.is_reconciling = initial_state.get("reconciling", False)

    def get_desired_state(self) -> Dict[str, Any]:
        return {"replicas": 3, "image": "nginx:1.21"}

    def get_actual_state(self) -> Dict[str, Any]:
        # Retorna o estado atual, incluindo um indicador de reconciliação
        return {"replicas": self.state["replicas"], "image": self.state["image"], "reconciling": self.is_reconciling}

    def simulate_drift_and_reconcile(self, drift_value: int, reconcile: bool):
        self.state["replicas"] = drift_value
        self.is_reconciling = reconcile

# --- Lógica de Detecção Refinada ---
def detect_drift_refined(client: MockK8sClientReconcile, desired: Dict[str, Any]) -> Tuple[bool, str]:
    """Detecta drift, ignorando estado transitório de reconciliação."""
    actual = client.get_actual_state()
    
    # 1. Verifica se está em processo de reconciliação (Drift Transitório)
    if actual.get("reconciling", False):
        return False, "TRANSITORY_RECONCILING"
    
    # 2. Compara estados (Drift Persistente)
    if actual["replicas"] != desired["replicas"] or actual["image"] != desired["image"]:
        return True, "DRIFT_DETECTED"
    
    # 3. Estado Sincronizado
    return False, "SYNC"

def run_reconciliation_test():
    desired = MockK8sClientReconcile(initial_state={}).get_desired_state()

    # Cenário 1: Sincronizado (Esperado: SYNC)
    client_sync = MockK8sClientReconcile({"replicas": 3, "image": "nginx:1.21"})
    drift, status = detect_drift_refined(client_sync, desired)

    # Cenário 2: Transitório (Reconciliando - Esperado: TRANSITORY_RECONCILING)
    client_transient = MockK8sClientReconcile({"replicas": 5, "image": "nginx:1.21", "reconciling": True})
    drift, status = detect_drift_refined(client_transient, desired)

    # Cenário 3: Persistente (Drift real, não reconciliando - Esperado: DRIFT_DETECTED)
    client_persistent = MockK8sClientReconcile({"replicas": 5, "image": "nginx:1.21"})
    client_persistent.simulate_drift_and_reconcile(drift_value=5, reconcile=False)
    drift, status = detect_drift_refined(client_persistent, desired)

    print("--- Teste de Reconciliação ---")
    print(f"Cenário 1 (Sync): Drift={drift}, Status={status}")
    print(f"Cenário 2 (Transient): Drift={drift}, Status={status}")
    print(f"Cenário 3 (Persistent): Drift={drift}, Status={status}")
    
    # Validação: O detector deve ignorar o estado transitório (Cenário 2)
    assert status != "DRIFT_DETECTED" and status == "TRANSITORY_RECONCILING"
    assert drift == False and status == "TRANSITORY_RECONCILING"
    
    # Validação: O detector deve capturar o drift persistente (Cenário 3)
    assert drift == True and status == "DRIFT_DETECTED"
    
    print("\nExperimento concluído com sucesso: Diferenciação entre drift transitório e persistente validada.")

if __name__ == "__main__":
    run_reconciliation_test()