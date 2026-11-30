import time
from typing import Dict, Any, Tuple

# --- Simulação de Componentes Reais com Estado de Reconciliação ---
class MockK8sClientReconcile:
    def __init__(self, initial_state: Dict[str, Any]):
        self.state = initial_state
        self.is_reconciling = False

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
    """Detecta drift, ignorando estados transitórios de reconciliação."""
    actual = client.get_actual_state()
    
    # 1. Verifica se o sistema está em processo de convergência (evita FP)
    if actual.get("reconciling", False):
        return False, "TRANSITORY_RECONCILING"
    
    # 2. Compara o estado final
    drift_detected = desired != {"replicas": actual["replicas"], "image": actual["image"]}
    
    return drift_detected, "DRIFT_DETECTED" if drift_detected else "SYNC"

def run_reconciliation_test():
    # Cenário 1: Sincronia (Esperado: SYNC)
    client_sync = MockK8sClientReconcile({"replicas": 3, "image": "nginx:1.21"})
    desired = client_sync.get_desired_state()
    drift, status = detect_drift_refined(client_sync, desired)
    
    # Cenário 2: Drift Transitório (Reconciliando - Esperado: SYNC/Ignorado)
    client_transient = MockK8sClientReconcile({"replicas": 5, "image": "nginx:1.21"})
    client_transient.simulate_drift_and_reconcile(drift_value=5, reconcile=True)
    drift, status = detect_drift_refined(client_transient, desired)

    # Cenário 3: Drift Persistente (Não Reconciliando - Esperado: DRIFT_DETECTED)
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