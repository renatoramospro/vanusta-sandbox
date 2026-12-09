import time
import random
from typing import Tuple, List

# --- Configurações do Teste ---
N_SAMPLES = 1000
TARGET_RECALL = 0.95
MAX_FP_RATE = 0.05
MAX_TOTAL_LATENCY_MS = 50.0
INFERENCE_LATENCY_MS = 10.0
MONITORING_OVERHEAD_TARGET_MS = 10.0

# --- Funções Matemáticas Nativas (Substituindo NumPy) ---
def sum_list(data: List[float]) -> float:
    return sum(data)

def mean_list(data: List[float]) -> float:
    if not data:
        return 0.0
    return sum_list(data) / len(data)

# --- Simulação de Modelo e Inferência (Baixa Latência) ---
def inferencia_modelo(features: List[float]) -> int:
    """Simula inferência rápida (10ms)."""
    time.sleep(INFERENCE_LATENCY_MS / 1000.0) 
    # Predição simples: 1 se soma > 1.5, 0 caso contrário
    return 1 if sum_list(features) > 1.5 else 0

# --- Simulação de Ataque Adversarial (FGSM) ---
def gerar_ataque_fgsm(original_features: List[float], epsilon: float = 0.01) -> List[float]:
    """Gera uma perturbação simples (simulando FGSM) usando random."""
    perturbation = [epsilon * random.gauss(0, 1) for _ in original_features]
    return [original_features[i] + perturbation[i] for i in range(len(original_features))]

# --- Mecanismo de Monitoramento (Inline/Leve) ---
def monitorar_inferencia(features: List[float], prediction: int) -> Tuple[bool, float]:
    """
    Monitoramento leve: verifica a norma da entrada (indicador de perturbação).
    Retorna (is_attack_detected, overhead_ms)
    """
    # Simulação de overhead de monitoramento (muito baixo)
    overhead = random.uniform(0.1, 1.5) 
    
    # Heurística de detecção: se a norma L2 for muito alta (indicando perturbação)
    norm_sq = sum(f*f for f in features)
    is_attack = norm_sq > 10.0 # Limiar heurístico
    
    return is_attack, overhead

# --- Função Principal de Teste ---
def test_system():
    # Geração de dados sintéticos (features de dimensão 5)
    true_labels = []
    features_original = []
    
    for _ in range(N_SAMPLES):
        # Simulação de dados normais (soma média ~1.0)
        features = [random.uniform(0.1, 0.3) for _ in range(5)]
        
        # Simulação de ataque (20% dos casos são ataques reais)
        if random.random() < 0.2:
            features = gerar_ataque_fgsm(features)
            true_labels.append(1) # Ataque real
        else:
            true_labels.append(0) # Normal
            
        features_original.append(features)

    # Execução do Pipeline
    predictions = []
    detections = []
    total_overhead_ms = 0.0
    
    start_total = time.perf_counter()
    
    for i in range(N_SAMPLES):
        features = features_original[i]
        
        # 1. Inferência
        prediction = inferencia_modelo(features)
        predictions.append(prediction)
        
        # 2. Monitoramento (Inline)
        is_attack, overhead = monitorar_inferencia(features, prediction)
        detections.append(is_attack)
        total_overhead_ms += overhead
        
    end_total = time.perf_counter()
    
    # 3. Análise de Resultados
    # Recall: Verdadeiro Positivo (Ataque detectado E era ataque) / Total de Ataques Reais
    true_attacks = sum(true_labels)
    true_positives = sum(1 for true, det in zip(true_labels, detections) if true and det)
    recall = true_positives / true_attacks if true_attacks > 0 else 0.0
    
    # FP Rate: Falso Positivo (Ataque detectado E NÃO era ataque) / Total de Não Ataques Reais
    false_positives = sum(1 for true, det in zip(true_labels, detections) if not true and det)
    total_non_attacks = N_SAMPLES - true_attacks
    fp_rate = false_positives / total_non_attacks if total_non_attacks > 0 else 0.0
    
    # Latência Total Média
    total_time_s = end_total - start_total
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