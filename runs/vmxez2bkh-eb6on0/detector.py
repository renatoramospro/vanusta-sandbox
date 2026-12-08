import numpy as np
import random

# --- Parâmetros de Simulação ---
WINDOW_SIZE = 50  # Tamanho da janela móvel
K_THRESHOLD = 3.0 # Fator de desvio-padrão (3-sigma)
BASE_RATE = 50.0 # Taxa de disparo normal (spikes/s)
ATTACK_RATE = 150.0 # Taxa de disparo durante o ataque
SIMULATION_STEPS = 300

def simulate_firing_rate(rate, noise_std=5.0):
    """Simula uma taxa de disparo com ruído Gaussiano."""
    return max(0, rate + np.random.normal(0, noise_std))

def run_detection_simulation():
    """Executa a simulação de detecção de anomalias."""
    firing_rates = []
    is_attack = [False] * SIMULATION_STEPS
    
    # Simulação: Normal (0-100), Ataque (101-150), Normal (151-300)
    for i in range(SIMULATION_STEPS):
        if 100 <= i < 150:
            is_attack[i] = True
            firing_rates.append(simulate_firing_rate(ATTACK_RATE))
        else:
            firing_rates.append(simulate_firing_rate(BASE_RATE))

    rates_array = np.array(firing_rates)
    
    # --- Mecanismo de Detecção (Janela Móvel) ---
    detected_anomalies = []
    
    for i in range(WINDOW_SIZE - 1, SIMULATION_STEPS):
        window = rates_array[i - WINDOW_SIZE + 1 : i + 1]
        mu = np.mean(window)
        sigma = np.std(window)
        current_rate = rates_array[i]
        
        # Sinalização de anomalia
        is_anomaly = current_rate > (mu + K_THRESHOLD * sigma)
        
        if is_anomaly:
            detected_anomalies.append(i)

    # --- Avaliação de Desempenho (Simulação de F1) ---
    true_positives = sum(1 for i in range(SIMULATION_STEPS) if is_attack[i] and i in detected_anomalies)
    false_positives = sum(1 for i in range(SIMULATION_STEPS) if not is_attack[i] and i in detected_anomalies)
    false_negatives = sum(1 for i in range(SIMULATION_STEPS) if is_attack[i] and i not in detected_anomalies)
    
    # Evitar divisão por zero
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    print(f"--- Resultados da Simulação de Detecção ---")
    print(f"Total de Ataques Simulados: {sum(is_attack)}")
    print(f"Total de Anomalias Detectadas: {len(detected_anomalies)}")
    print(f"Métricas de Avaliação: Precisão={precision:.4f}, Recall={recall:.4f}, F1-Score={f1_score:.4f}")
    
    # Verificação do critério de sucesso (F1 >= 0.90)
    if f1_score >= 0.90:
        print("\n[SUCESSO] Critério de F1-Score >= 0.90 atingido.")
    else:
        print("\n[FALHA] Critério de F1-Score >= 0.90 não atingido.")

if __name__ == "__main__":
    run_detection_simulation()