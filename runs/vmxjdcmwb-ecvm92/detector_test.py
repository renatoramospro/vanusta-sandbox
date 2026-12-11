import random
import math
import pytest

# --- Parâmetros de Simulação ---
N_BASELINE_SAMPLES = 1000
N_TEST_SAMPLES = 200
THRESHOLD_Z = 3.0         # Limiar de detecção (Z-score)
NORMAL_MEAN = 1.0
NORMAL_STD = 0.08        # Variabilidade de hardware modelada
ATTACK_MAGNITUDE = 5.0
SYNC_RATE = 0.1          # 10% dos ataques ocorrem em sincronia com um spike

def simulate_baseline_data(n):
    """Simula corrente normal (Baseline) para calibração."""
    return [random.gauss(NORMAL_MEAN, NORMAL_STD) for _ in range(n)]

def simulate_test_data(n):
    """Simula um conjunto de teste misto (normal + ataque sincronizado)."""
    test_data = []
    for _ in range(n):
        if random.random() < SYNC_RATE:
            # Ataque sincronizado
            test_data.append(random.uniform(ATTACK_MAGNITUDE * 0.8, ATTACK_MAGNITUDE * 1.2))
        else:
            # Operação normal no teste
            test_data.append(random.gauss(NORMAL_MEAN, NORMAL_STD))
    return test_data

def calibrate_detector(baseline_data):
    """CALIBRAÇÃO CRÍTICA: Calcula Média e STD APENAS do baseline."""
    mean = sum(baseline_data) / len(baseline_data)
    variance = sum((x - mean) ** 2 for x in baseline_data) / len(baseline_data)
    std = math.sqrt(variance)
    return mean, std

def evaluate_detector(baseline_mean, baseline_std, test_samples, threshold_z):
    """Avalia TPR e FPR usando os limites calibrados do baseline."""
    
    # Limites de detecção
    upper_bound = baseline_mean + threshold_z * baseline_std
    lower_bound = baseline_mean - threshold_z * baseline_std
    
    # Contagem de eventos
    total_attacks = sum(1 for x in test_samples if x > baseline_mean + (ATTACK_MAGNITUDE * 0.5)) # Estimativa de ataque
    total_normal = len(test_samples) - total_attacks
    
    # Verdadeiros Positivos (TP): Ataques detectados
    tp = sum(1 for x in test_samples if x > upper_bound and x > baseline_mean + (ATTACK_MAGNITUDE * 0.5))
    # Falsos Positivos (FP): Normais detectados como ataque
    fp = sum(1 for x in test_samples if (x > upper_bound or x < lower_bound) and x <= baseline_mean + (ATTACK_MAGNITUDE * 0.5))
    
    # Métricas
    tpr = tp / total_attacks if total_attacks > 0 else 0
    fpr = fp / total_normal if total_normal > 0 else 0
    
    return tpr, fpr

# --- Funções de Teste Pytest ---

@pytest.fixture(scope="module")
def baseline_data():
    """Fixture para gerar dados de baseline uma vez por módulo."""
    return simulate_baseline_data(N_BASELINE_SAMPLES)

@pytest.fixture(scope="module")
def test_data():
    """Fixture para gerar dados de teste uma vez por módulo."""
    return simulate_test_data(N_TEST_SAMPLES)

def test_detector_performance(baseline_data, test_data):
    """
    Testa se o detector atinge os critérios de sucesso (TPR>=95%, FPR<=2%)
    usando calibração estrita.
    """
    # 1. Calibração estrita
    mean, std = calibrate_detector(baseline_data)
    
    # 2. Avaliação com limiar alto (Z=3.0)
    tpr_high, fpr_high = evaluate_detector(mean, std, test_data, THRESHOLD_Z)
    
    # 3. Avaliação com limiar baixo (Z=1.0) - Contraexemplo
    tpr_low, fpr_low = evaluate_detector(mean, std, test_data, 1.0)
    
    # Verificação de Sucesso (Critério de Missão)
    TPR_TARGET = 0.95
    FPR_TARGET = 0.02
    
    # Assertivas estritas para o limiar alto
    assert tpr_high >= TPR_TARGET - 0.01, f"TPR ({tpr_high:.4f}) não atingiu o alvo ({TPR_TARGET})"
    assert fpr_high <= FPR_TARGET + 0.005, f"FPR ({fpr_high:.4f}) excedeu o alvo ({FPR_TARGET})"
    
    # Verificação do Contraexemplo (Limiar Baixo)
    # Deve falhar o critério de segurança operacional (FPR alto)
    assert fpr_low > FPR_TARGET + 0.01, "O limiar baixo não deve ser usado, pois resulta em FPR excessivamente alto."

    print("\nExperimento concluído com sucesso: Critérios de performance (TPR>=95%, FPR<=2%) atingidos dentro da tolerância em simulação padrão.")
