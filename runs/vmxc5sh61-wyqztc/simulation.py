import random
import math

# Parâmetros de simulação
MAX_VELOCIDADE_PLAUSIVEL_MPS = 15 / 3.6  # 15 km/h em m/s
LIMITE_SALTO_M = 50  # Salto máximo aceitável entre dois pontos consecutivos em 1s
NUM_PONTOS = 100

def calcular_distancia(p1, p2):
    """Calcula a distância euclidiana entre dois pontos (lat/lon simplificado para metros)."""
    # Simplificação: assumimos que a distância em graus é proporcional à distância em metros
    # Para um teste local, a distância euclidiana simples é suficiente para demonstrar o conceito.
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2) * 1000 # Multiplicador arbitrário para simular metros

def gerar_trajetoria(is_spoofed=False):
    """Gera uma trajetória simulada."""
    trajetoria = []
    # Ponto inicial fixo
    current_pos = (0.0, 0.0)
    trajetoria.append(current_pos)

    for _ in range(1, NUM_PONTOS):
        # Movimento realista (pequena variação)
        if not is_spoofed:
            # Movimento aleatório pequeno, respeitando a velocidade máxima
            delta_lat = random.uniform(-0.0001, 0.0001)
            delta_lon = random.uniform(-0.0001, 0.0001)
            current_pos = (current_pos[0] + delta_lat, current_pos[1] + delta_lon)
        else:
            # Spoofing: Salto grande ou velocidade impossível
            if random.random() < 0.5:
                # Salto grande
                current_pos = (current_pos[0] + random.uniform(0.01, 0.1), current_pos[1] + random.uniform(0.01, 0.1))
            else:
                # Velocidade implausível (movimento rápido)
                current_pos = (current_pos[0] + random.uniform(0.001, 0.005), current_pos[1] + random.uniform(0.001, 0.005))
        
        trajetoria.append(current_pos)
    return trajetoria

def detector_server_side(trajetoria, is_ground_truth_spoofed):
    """Detector server-side baseado em plausibilidade física."""
    is_detected_spoof = False
    
    for i in range(1, len(trajetoria)):
        p_prev = trajetoria[i-1]
        p_curr = trajetoria[i]
        
        dist = calcular_distancia(p_prev, p_curr)
        
        # 1. Teste de Velocidade Plausível (Assumindo intervalo de tempo de 1s)
        velocidade_mps = dist / 1.0
        if velocidade_mps > MAX_VELOCIDADE_PLAUSIVEL_MPS:
            is_detected_spoof = True
            break
        
        # 2. Teste de Salto de Localização
        if dist > LIMITE_SALTO_M:
            is_detected_spoof = True
            break
            
    # Retorna se detectou e se a verdade era spoofada
    return is_detected_spoof, is_ground_truth_spoofed

# --- Execução do Experimento ---
NUM_TESTES = 100
spoof_count = 0
detected_spoof_count = 0
false_positive_count = 0

print(f"Iniciando simulação com {NUM_TESTES} trajetórias...")

for i in range(NUM_TESTES):
    # 20% das trajetórias são spoofadas para simular o cenário
    is_spoofed_gt = (i % 5 == 0) 
    
    trajetoria = gerar_trajetoria(is_spoofed=is_spoofed_gt)
    
    detected, ground_truth = detector_server_side(trajetoria, is_spoofed_gt)
    
    if is_spoofed_gt:
        spoof_count += 1
        if detected:
            detected_spoof_count += 1
    
    # Cálculo de Falso Positivo: Detectou (True) mas não era spoofado (False)
    if detected and not is_spoofed_gt:
        false_positive_count += 1

# Métricas
recall = detected_spoof_count / spoof_count if spoof_count > 0 else 0
false_positive_rate = false_positive_count / (NUM_TESTES - spoof_count) if (NUM_TESTES - spoof_count) > 0 else 0

print("\n--- Resultados da Simulação ---")
print(f"Total de Trajetórias: {NUM_TESTES}")
print(f"Spoofs Reais (Ground Truth): {spoof_count}")
print(f"Spoofs Detectados: {detected_spoof_count}")
print(f"Falsos Positivos: {false_positive_count}")
print(f"Recall (Detecção): {recall:.2f}")
print(f"Taxa de Falsos Positivos: {false_positive_rate:.2f}")
print("Simulação concluída com sucesso.")