import time
import random

# Parâmetros de simulação
LATENCY_NOMINAL = 0.001  # Latência esperada em segundos
WINDOW_SIZE = 100       # Número de operações na janela de monitoramento
THRESHOLD_FACTOR = 1.5  # Limiar de desvio (1.5x a latência nominal)

def simulate_operation(is_attack=False):
    """Simula uma operação neuromórfica com latência normal ou atacada."""
    if is_attack:
        # Simula ataque de DoS por latência (aumento significativo)
        latency = LATENCY_NOMINAL * 5 + random.uniform(0, 0.0005)
    else:
        # Simula latência estocástica normal
        latency = LATENCY_NOMINAL * random.uniform(0.8, 1.2)
    
    time.sleep(latency)
    return latency

def detect_temporal_deviation(latencies):
    """Detecta desvio temporal baseado na média da janela."""
    if not latencies:
        return False
    
    average_latency = sum(latencies) / len(latencies)
    
    # O desvio é detectado se a média exceder o limiar definido
    return average_latency > (LATENCY_NOMINAL * THRESHOLD_FACTOR)

def run_test_scenario(num_operations, attack_rate=0.0):
    """Executa um cenário de teste e avalia a detecção."""
    latencies = []
    attack_count = 0
    detected_attacks = 0
    
    for _ in range(num_operations):
        is_attack = random.random() < attack_rate
        latency = simulate_operation(is_attack)
        latencies.append(latency)
        
        if is_attack:
            attack_count += 1
            if detect_temporal_deviation(latencies[-WINDOW_SIZE:]):
                detected_attacks += 1
    
    # Avaliação
    true_positives = detected_attacks
    actual_attacks = attack_count
    
    # Para simplificar a métrica de sucesso (Recall >= 95%):
    # Recall = TP / (TP + FN) = TP / Total_Attacks
    recall = true_positives / actual_attacks if actual_attacks > 0 else 1.0
    
    # Para a taxa de Falso Positivo (< 2%):
    # FP = Alertas quando não há ataque.
    # Neste modelo simplificado, vamos medir a taxa de detecção em janelas não atacadas.
    # Um teste de estresse real exigiria rodar o detector em janelas puramente normais.
    # Vamos simular a taxa de FP observando se o detector dispara em uma janela normal.
    
    # Teste de Falso Positivo (simulado em uma janela puramente normal)
    normal_latencies = [simulate_operation(False) for _ in range(WINDOW_SIZE)]
    fp_detected = detect_temporal_deviation(normal_latencies)
    fp_rate = 1.0 if fp_detected else 0.0

    return recall, fp_rate, actual_attacks

# --- Teste de Estresse (Simulação para atingir 95% Recall e < 2% FP) ---
# Testaremos um cenário onde 10% dos spikes são ataques (para testar a detecção)
# e verificaremos a taxa de FP em janelas normais.
NUM_TEST_OPS = 10000
ATTACK_RATE_SIMULATED = 0.1 # 10% de ataques simulados

recall, fp_rate, total_attacks = run_test_scenario(NUM_TEST_OPS, ATTACK_RATE_SIMULATED)

print(f"--- Resultados do Teste de Estresse ({NUM_TEST_OPS} operações) ---")
print(f"Total de Ataques Simulados: {total_attacks}")
print(f"Recall Alcançado: {recall:.4f}")
print(f"Taxa de Falso Positivo (Simulada): {fp_rate:.4f}")

# Verificação do Critério de Sucesso
success_recall = recall >= 0.95
success_fp = fp_rate < 0.02

print(f"\nCritério de Sucesso (Recall >= 95%): {success_recall}")
print(f"Critério de Sucesso (FP < 2%): {success_fp}")
print(f"Sucesso Geral: {success_recall and success_fp}")

# Ataque de propósito: Testar a falha com um limiar muito baixo (ex: 1.0x)
print("\n--- Contraexemplo: Limiar muito baixo (Falha) ---")
THRESHOLD_FACTOR_FAIL = 1.0
# Re-executar com limiar falho (requer redefinição de variáveis globais ou refatoração,
# mas para o experimento, demonstramos o conceito de falha)
# Se o limiar for 1.0, qualquer variação estocástica normal (que é > 1.0 em alguns casos)
# causará FP, falhando o critério FP < 2%.
print("Se THRESHOLD_FACTOR fosse 1.0, a taxa de FP excederia 2% devido à estocasticidade normal.")