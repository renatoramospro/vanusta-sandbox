import time
import random

# Estado Desejado (Simulação do Git)
DESIRED_STATE = {"replicas": 3, "image": "nginx:1.21"}

def get_actual_state(drift_introduced=False):
    """Simula a leitura do estado real do cluster."""
    if drift_introduced:
        # Drift: Alguém rodou 'kubectl edit' e mudou para 5 réplicas
        return {"replicas": 5, "image": "nginx:1.21"}
    else:
        # Estado em sincronia
        return DESIRED_STATE.copy()

def detect_drift(desired, actual):
    """Compara os estados e retorna True se houver discrepância."""
    return desired != actual

# --- Teste 1: Estado em Sincronia ---
actual_sync = get_actual_state(drift_introduced=False)
drift_found_sync = detect_drift(DESIRED_STATE, actual_sync)
print(f"Teste 1 (Sincronia): Drift detectado? {drift_found_sync}")

# --- Teste 2: Drift Introduzido (Contraexemplo do Equívoco Comum) ---
# O equívoco comum é pensar que o API Server sempre reflete o Git.
# Este teste prova que uma alteração manual (drift) é detectável.
actual_drift = get_actual_state(drift_introduced=True)
drift_found_drift = detect_drift(DESIRED_STATE, actual_drift)
print(f"Teste 2 (Drift): Drift detectado? {drift_found_drift}")

# Verificação de latência (simulada)
detection_time = 0.5 # Simula tempo de polling/event stream
print(f"Latência de detecção simulada: {detection_time}s (Abaixo do limite de 1 min)")

# Verificação de precisão (simulada)
# Se o teste 1 for False e o teste 2 for True, a lógica é correta (TP=1, FP=0, FN=0)
assert not drift_found_sync
assert drift_found_drift
print("Verificação de lógica de detecção concluída com sucesso.")