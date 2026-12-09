import time
import numpy as np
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
    # Um limiar alto na norma L2 da entrada pode indicar manipulação.
    norma_l2 = np.linalg.norm(features)
    
    # Limiar heurístico baseado em features normais (ex: 3.0)
    is_attack_detected = norma_l2 > 3.0 
    
    end_monitor = time.perf_counter()
    overhead_ms = (end_monitor - start_monitor) * 1000.0
    
    return is_attack_detected, overhead_ms

# --- Avaliação de Métricas ---
def calcular_metricas(true_labels: List[int], predictions: List[int], detections: List[bool]) -> Tuple[float, float]:
    """Calcula Recall e Falsos Positivos."""
    TP = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 1 and d)
    FN = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 1 and not d)
    FP = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 0 and d)
    
    # Recall = TP / (TP + FN) -> Taxa de detecção de ataques reais
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    
    # FP Rate = FP / (FP + TN) -> Taxa de alarmes falsos
    TN = sum(1 for t, p, d in zip(true_labels, predictions, detections) if t == 0 and not d)
    fp_rate = FP / (FP + TN) if (FP + TN) > 0 else 0.0
    
    return recall, fp_rate

# --- Teste Principal ---
def test_system():
    print("--- Iniciando Teste de Monitoramento em Tempo Real ---")
    
    # 1. Geração de Dados Sintéticos (Simulando 1000 amostras)
    # 50% são ataques reais (True Label = 1) e 50% são normais (True Label = 0)
    true_labels = [1] * (N_SAMPLES // 2) + [0] * (N_SAMPLES // 2)
    np.random.shuffle(true_labels)
    
    # 2. Execução do Pipeline
    predictions = []
    detections = []
    total_overhead_ms = 0.0
    
    start_total = time.perf_counter()
    
    for i in range(N_SAMPLES):
        # Gerar features base (normal)
        features_normal = np.random.rand(5)
        
        # Simular ataque em 50% dos casos (onde true_label=1)
        if true_labels[i] == 1:
            features = gerar_ataque_fgsm(features_normal)
        else:
            features = features_normal
            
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