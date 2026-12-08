import numpy as np
import random
from collections import deque

# --- Parâmetros de Simulação ---
WINDOW_SIZE = 50  # Tamanho da janela móvel
K_THRESHOLD = 3.0 # Fator de desvio-padrão (3-sigma)
BASE_RATE = 50.0 # Taxa de disparo normal (spikes/s)
ATTACK_RATE_INCREASE = 150.0 # Taxa de disparo durante o ataque de aumento
ATTACK_RATE_DECREASE = 10.0 # Taxa de disparo durante o ataque de diminuição
SIMULATION_STEPS = 300

# Simulação de um processo de disparo mais realista (Poisson)
def simulate_poisson_spike(rate):
    """Simula o número de spikes em um intervalo de tempo (assumindo dt=1s)."""
    # Retorna o número discreto de spikes
    return np.random.poisson(rate)

def run_detection_simulation():
    """Executa a simulação de detecção de anomalias com múltiplos ataques."""
    
    # 1. Geração de Dados (Usando spikes discretos)
    spike_counts = []
    is_attack = [False] * SIMULATION_STEPS
    
    # Simulação de cenários: Normal (0-100), Ataque Aumento (101-150), Normal (151-200), Ataque Diminuição (201-250), Normal (251-300)
    for i in range(SIMULATION_STEPS):
        rate = BASE_RATE
        if 100 <= i < 150:
            rate = ATTACK_RATE_INCREASE
            is_attack[i] = True
        elif 200 <= i < 250:
            rate = ATTACK_RATE_DECREASE
            is_attack[i] = True
        
        # CORREÇÃO: Usar o resultado discreto de Poisson, não a taxa média
        spike_counts.append(simulate_poisson_spike(rate))

    counts_array = np.array(spike_counts)
    
    # 2. Mecanismo de Detecção (Janela Móvel)
    detected_anomalies = []
    
    # Usamos deque para eficiência O(1) na manutenção da janela
    count_window = deque(maxlen=WINDOW_SIZE)
    
    for i in range(SIMULATION_STEPS):
        current_count = counts_array[i]
        count_window.append(current_count)
        
        if len(count_window) == WINDOW_SIZE:
            window_array = np.array(count_window)
            mu = np.mean(window_array)
            sigma = np.std(window_array)
            
            # Sinalização de anomalia baseada no count
            is_anomaly = current_count > (mu + K_THRESHOLD * sigma) or current_count < (mu - K_THRESHOLD * sigma)
            
            if is_anomaly:
                detected_anomalies.append(i)

    # 3. Avaliação de Desempenho (F1-Score)
    
    # Verdadeiros Positivos (Ataque detectado)
    true_positives = sum(1 for i in detected_anomalies if is_attack[i])
    
    # Falsos Positivos (Normal classificado como ataque)
    false_positives = sum(1 for i in detected_anomalies if not is_attack[i])
    
    # Falsos Negativos (Ataque não detectado)
    total_attacks = sum(is_attack)
    false_negatives = total_attacks - true_positives

    # Cálculo de Métricas
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    print(f"--- Resultados da Simulação de Detecção (Spikes Discretos) ---")
    print(f"Total de Ataques Simulados (Aumento + Diminuição): {total_attacks}")
    print(f"Total de Anomalias Detectadas: {len(detected_anomalies)}")
    print(f"Métricas de Avaliação: Precisão={precision:.4f}, Recall={recall:.4f}, F1-Score={f1_score:.4f}")
    
    # Verificação do critério de sucesso (F1 >= 0.90)
    if f1_score >= 0.90:
        print("\n[SUCESSO] Critério de F1-Score >= 0.90 atingido.")
    else:
        print("\n[FALHA] Critério de F1-Score >= 0.90 não atingido.")

if __name__ == "__main__":
    run_detection_simulation()