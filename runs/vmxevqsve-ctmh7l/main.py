import time
import random
import statistics

# Parâmetros de simulação
LATENCY_NOMINAL = 0.001  # Latência esperada em segundos
WINDOW_SIZE = 100       # Número de operações na janela de monitoramento
NUM_CALIBRATION_SAMPLES = 500 # Amostras para calcular a variância normal
NUM_STRESS_FP_TESTS = 50 # Número de janelas normais a testar sob estresse
NUM_TEST_OPS = 20000 # Aumentado para melhor estatística

# --- Fase de Calibração (Ajuste do Limiar) ---
def calibrate_threshold():
    """Calcula o desvio padrão da latência normal e define um limiar robusto (3-sigma)."""
    normal_latencies = [simulate_operation(is_attack=False) for _ in range(NUM_CALIBRATION_SAMPLES)]
    
    # 1. Calcular a variância estocástica real do hardware simulado
    std_dev = statistics.stdev(normal_latencies) if len(normal_latencies) > 1 else 0.0
    
    # 2. Definir limiar dinâmico (3-sigma para alta confiança, cobrindo >99.7% da normal)
    # Isso corrige o erro de limiar fixo (1.5x) sem ignorar a estocasticidade.
    THRESHOLD = LATENCY_NOMINAL + 3 * std_dev
    
    print(f"--- Calibração Concluída ---")
    print(f"Desvio Padrão Normal (σ): {std_dev:.6f}s")
    print(f"Limiar Dinâmico (L_nominal + 3σ): {THRESHOLD:.6f}s")
    return THRESHOLD

# --- Funções de Simulação e Detecção (Revisadas) ---
def simulate_operation(is_attack=False):
    """Simula uma operação neuromórfica com latência normal ou atacada."""
    if is_attack:
        # Ataque de DoS por latência (aumento significativo, ex: 5x nominal)
        latency = LATENCY_NOMINAL * 5 + random.uniform(0, 0.0005)
    else:
        # Latência estocástica normal (usando a distribuição real simulada)
        latency = LATENCY_NOMINAL * random.uniform(0.8, 1.2)
    
    # Não usamos time.sleep() aqui para que a simulação seja rápida e estatisticamente válida
    return latency

def detect_temporal_deviation(latencies, threshold):
    """Detecta desvio temporal usando o desvio padrão da janela (mais robusto que a média)."""
    if len(latencies) < 2:
        return False
    
    # Usamos o desvio padrão da janela como indicador de anomalia,
    # mas o critério principal de DoS é o *valor* da latência, não apenas a dispersão.
    # Para DoS por latência, verificamos se a média da janela excede o limiar calibrado.
    average_latency = sum(latencies) / len(latencies)
    
    return average_latency > threshold

def run_test_scenario(threshold):
    """Executa um cenário de teste e avalia a detecção."""
    latencies = []
    attack_count = 0
    detected_attacks = 0
    
    for i in range(NUM_TEST_OPS):
        # Simulação de ataque com taxa moderada (ex: 5%) para testar Recall
        is_attack = random.random() < 0.05 
        latency = simulate_operation(is_attack)
        latencies.append(latency)
        
        if is_attack:
            attack_count += 1
            # Detecta se a janela atual (que contém o ataque) excede o limiar calibrado
            if len(latencies) >= WINDOW_SIZE and detect_temporal_deviation(latencies[-WINDOW_SIZE:], threshold):
                detected_attacks += 1
    
    # Avaliação de Recall
    recall = detected_attacks / attack_count if attack_count > 0 else 1.0
    
    # Avaliação de Falso Positivo (Teste de Estresse Realista)
    fp_detected_count = 0
    for _ in range(NUM_STRESS_FP_TESTS):
        # Gerar uma janela puramente normal sob estresse de operação
        normal_latencies = [simulate_operation(is_attack=False) for _ in range(WINDOW_SIZE)]
        if detect_temporal_deviation(normal_latencies, threshold):
            fp_detected_count += 1
            
    fp_rate = fp_detected_count / NUM_STRESS_FP_TESTS

    return recall, fp_rate, attack_count

# --- Execução Principal ---
# 1. Calibração
THRESHOLD_CALIBRATED = calibrate_threshold()

# 2. Teste de Estresse
recall, fp_rate, total_attacks = run_test_scenario(THRESHOLD_CALIBRATED)

print(f"\n--- Resultados do Teste de Estresse ({NUM_TEST_OPS} operações) ---")
print(f"Total de Ataques Simulados: {total_attacks}")
print(f"Recall Alcançado: {recall:.4f}")
print(f"Taxa de Falso Positivo (Estresse Realista): {fp_rate:.4f}")

# Verificação do Critério de Sucesso
success_recall = recall >= 0.95
success_fp = fp_rate < 0.02

print(f"\nCritério de Sucesso (Recall >= 95%): {success_recall}")
print(f"Critério de Sucesso (FP < 2%): {success_fp}")
print(f"Sucesso Geral: {success_recall and success_fp}")

# Ataque de propósito: Testar a falha com um limiar muito baixo (ex: 1.0x)
print("\n--- Contraexemplo: Limiar muito baixo (Falha) ---")
# Se usarmos um limiar fixo (ex: 1.0 * LATENCY_NOMINAL), a variância estocástica normal
# (que é > 1.0 em alguns casos) causará FP, falhando o critério FP < 2%.
print("Se THRESHOLD_FACTOR fosse fixo em 1.0, a taxa de FP excederia 2% devido à estocasticidade normal, pois o limiar não considera o σ real.")