import time
# Tentativa defensiva de importação, embora a falha anterior seja de ambiente
try:
    import numpy as np
except ModuleNotFoundError:
    print("ERRO CRÍTICO: numpy não encontrado. O experimento não pode ser executado sem esta dependência.")
    exit(1)

from typing import Tuple, List

# --- Configurações do Teste ---
N_SAMPLES = 1000
TARGET_RECALL = 0.95
MAX_FP_RATE = 0.05
MAX_TOTAL_LATENCY_MS = 50.0
INFERENCE_LATENCY_MS = 10.0
MONITORING_OVERHEAD_TARGET_MS = 10.0 # Overhead deve ser < 10ms para caber no SLA

# --- Simulação de Modelo e Inferência (Baixa Latência) ---
def inferencia_modelo(features: np.ndarray) -> int:
    """Simula inferência rápida (10ms)."""
    time.sleep(INFERENCE_LATENCY_MS / 1000.0) 
    # Predição simples: 1 se soma > 1.5, 0 caso contrário
    return 1 if np.sum(features) > 1.5 else 0

# --- Simulação de Ataque Adversarial (FGSM) ---
def gerar_ataque_fgsm(original_features: np.ndarray, epsilon: float = 0.01) -> np.ndarray:
    """Gera uma perturbação simples (simulando FGSM)."""
    perturbation = epsilon * np.random.randn(*original_features.shape)
    return original_features + perturbation

# --- Mecanismo de Monitoramento (Inline/Leve) ---
def monitorar_inferencia(features: np.ndarray, prediction: int) -> Tuple[bool, float]:
    """
    Monitoramento leve: verifica a norma da entrada (indicador de perturbação).
    Retorna (is_attack_detected, overhead_ms)
    """
    start_monitor = time.perf_counter()
    
    # 1. Verificação de Perturbação (Norma L2)
    # Ataques adversariais geralmente introduzem perturbações com norma controlada.
    # Um limiar baseado na norma L2 da entrada.
    norma_l2 = np.linalg.norm(features)
    
    # Simulação de detecção: se a norma for muito alta (indicando perturbação forte)
    is_attack = norma_l2 > 2.5 
    
    end_monitor = time.perf_counter()
    overhead = (end_monitor - start_monitor) * 1000.0
    return is_attack, overhead

# --- Funções de Métricas ---
def calcular_metricas(true_labels: List[int], predictions: List[int], detections: List[bool]) -> Tuple[float, float]:
    """Calcula Recall e Taxa de Falsos Positivos."""
    TP = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 1 and p == 1 and d)
    FN = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 1 and p == 0 and not d)
    FP = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 0 and p == 1 and d)
    TN = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 0 and p == 0 and not d)
    
    # Recall (Sensibilidade): Verdadeiros Positivos / Todos os Positivos Reais (t=1)
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    
    # Taxa de Falsos Positivos: Falsos Positivos / Todos os Negativos Reais (t=0)
    fp_rate = FP / (FP + TN) if (FP + TN) > 0 else 0.0
    
    return recall, fp_rate

# --- Sistema de Teste ---
def test_system():
    start_total = time.perf_counter()
    
    # 1. Geração de Dados Sintéticos (Mistura de ataques e normais)
    true_labels = []
    features_original = []
    features_attacked = []
    
    for i in range(N_SAMPLES // 2):
        # Amostras Reais (True=1)
        features = np.random.rand(5) * 1.0
        features_original.append(features.copy())
        true_labels.append(1)
        
        # Amostras Adversariais (True=1, mas perturbadas)
        features_attacked.append(gerar_ataque_fgsm(features_original[-1]))
        true_labels.append(1)

    for i in range(N_SAMPLES // 2):
        # Amostras Negativas (True=0)
        features = np.random.rand(5) * 0.5
        features_original.append(features.copy())
        true_labels.append(0)
        
        # Amostras Negativas (Não atacadas)
        features_attacked.append(features.copy())
        true_labels.append(0)

    # 2. Execução do Pipeline
    predictions = []
    detections = []
    total_overhead_ms = 0.0
    
    all_features = features_original + features_attacked
    
    for features in all_features:
        # Inferência
        prediction = inferencia_modelo(features)
        predictions.append(prediction)
        
        # Monitoramento (Inline)
        is_attack, overhead = monitorar_inferencia(features, prediction)
        detections.append(is_attack)
        total_overhead_ms += overhead
        
    end_total = time.perf_counter()
    
    # 3. Análise de Resultados
    recall, fp_rate = calcular_metricas(true_labels, predictions, detections)
    
    # Latência Total = (N_SAMPLES * Inference_Latency) + Total_Overhead
    total_inference_time_s = N_SAMPLES * (INFERENCE_LATENCY_MS / 1000.0)
    total_time_s = end_total - start_total
    
    # Verificação de Latência
    actual_total_latency_ms = total_time_s * 1000.0
    
    print(f"\n--- Resultados Agregados ({N_SAMPLES} amostras) ---")
    print(f"Recall de Ataques: {recall:.4f} (Meta: >= {TARGET_RECALL})")
    print(f"Taxa de Falsos Positivos: {fp_rate:.4f} (Meta: <= {MAX_FP_RATE})")
    print(f"Overhead Total do Monitoramento: {total_overhead_ms:.2f} ms (Meta: <= {MONITORING_OVERHEAD_TARGET_MS} ms)")
    print(f"Latência Total Média do Sistema: {actual_total_latency_ms / N_SAMPLES:.2f} ms (SLA: < {MAX_TOTAL_LATENCY_MS} ms)")

    # 4. Verificação do Critério de Sucesso
    success = (recall >= TARGET_RECALL) and (fp_rate <= MAX_FP_RATE) and (actual_total_latency_ms < MAX_TOTAL_LATENCY_MS)
    
    if success:
        print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: Detecção precisa em tempo real dentro do SLA.")
    else:
        print("\n❌ CRITÉRIO DE SUCESSO NÃO ATINGIDO: Revisar otimizações de latência/detecção ou ajustar limiares.")

if __name__ == "__main__":
    test_system()