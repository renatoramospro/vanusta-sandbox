import time
import numpy as np
from typing import Tuple

# --- Simulação de Modelo e Inferência (Baixa Latência) ---
def inferencia_modelo(features: np.ndarray) -> int:
    """Simula inferência rápida (e.g., modelo leve em ONNX/TensorRT)."""
    # Simula 10ms de inferência
    time.sleep(0.010) 
    # Predição simples baseada na soma das features
    return 1 if np.sum(features) > 1.5 else 0

# --- Simulação de Ataque Adversarial (FGSM) ---
def gerar_ataque_fgsm(original_features: np.ndarray, epsilon: float = 0.01) -> np.ndarray:
    """Gera uma perturbação simples (simulando FGSM)."""
    # Simula o cálculo do gradiente e aplicação da perturbação
    perturbation = epsilon * np.random.randn(*original_features.shape)
    return original_features + perturbation

# --- Mecanismo de Monitoramento (Inline/Leve) ---
def monitorar_inferencia(features: np.ndarray, prediction: int) -> Tuple[bool, float]:
    """
    Monitoramento leve: verifica a norma da entrada (indicador de perturbação)
    e simula a verificação de desvio de distribuição.
    Retorna (is_attack_detected, overhead_ms)
    """
    start_monitor = time.perf_counter()
    
    # 1. Verificação de Perturbação (Análise de Invariância Leve)
    # Em um cenário real, compararíamos a norma da entrada com um limiar estatístico.
    # Aqui, simulamos que entradas muito "ruidosas" ou fora da distribuição normal são suspeitas.
    norma_entrada = np.linalg.norm(features)
    is_suspicious = norma_entrada > 3.0 # Limiar arbitrário para simulação
    
    # 2. Simulação de Desvio de Distribuição (PSI/KS leve)
    # Em produção, isso seria um check estatístico rápido contra a baseline.
    is_drift = np.random.rand() < 0.01 # 1% de chance de drift simulado
    
    is_attack_detected = is_suspicious or is_drift
    
    end_monitor = time.perf_counter()
    overhead_ms = (end_monitor - start_monitor) * 1000
    
    return is_attack_detected, overhead_ms

# --- Teste de Sucesso ---
def test_system():
    # Configurações de teste
    N_TESTS = 1000
    TARGET_LATENCY_MS = 50.0
    TARGET_OVERHEAD_MS = 10.0
    TARGET_RECALL = 0.95
    TARGET_FP_RATE = 0.05
    
    # Dados de teste
    original_features = np.random.rand(5) * 1.0
    
    # Cenário 1: Inferência Normal
    normal_features = original_features + np.random.normal(0, 0.01, 5)
    
    # Cenário 2: Ataque Adversarial (FGSM)
    attack_features = gerar_ataque_fgsm(original_features, epsilon=0.1)
    
    # Métricas de teste
    detected_attacks = 0
    false_positives = 0
    total_latency = 0
    total_overhead = 0
    
    print("--- Iniciando Teste de Monitoramento em Tempo Real ---")
    
    for i in range(N_TESTS // 2):
        # Teste Normal
        start_total = time.perf_counter()
        pred_normal = inferencia_modelo(normal_features)
        detected, overhead = monitorar_inferencia(normal_features, pred_normal)
        end_total = time.perf_counter()
        
        total_latency += (end_total - start_total) * 1000
        total_overhead += overhead
        
        if detected:
            false_positives += 1
            
        # Teste de Ataque
        start_total = time.perf_counter()
        pred_attack = inferencia_modelo(attack_features)
        detected, overhead = monitorar_inferencia(attack_features, pred_attack)
        end_total = time.perf_counter()
        
        total_latency += (end_total - start_total) * 1000
        total_overhead += overhead
        
        if detected:
            detected_attacks += 1
        else:
            # Se é um ataque e não detectamos, é um Falso Negativo (não contado em FP)
            pass 
            
    # Cálculo de Métricas
    total_attacks_simulated = N_TESTS // 2
    recall = detected_attacks / total_attacks_simulated if total_attacks_simulated > 0 else 0
    fp_rate = false_positives / (N_TESTS // 2) if (N_TESTS // 2) > 0 else 0
    avg_latency = total_latency / N_TESTS
    avg_overhead = total_overhead / N_TESTS
    
    print(f"\n--- Resultados Agregados ({N_TESTS} iterações) ---")
    print(f"Média de Latência Total: {avg_latency:.2f} ms (Meta < {TARGET_LATENCY_MS} ms)")
    print(f"Média de Overhead Monitoramento: {avg_overhead:.2f} ms (Meta < {TARGET_OVERHEAD_MS} ms)")
    print(f"Recall de Ataques Detectados: {recall:.4f} (Meta >= {TARGET_RECALL})")
    print(f"Taxa de Falsos Positivos: {fp_rate:.4f} (Meta <= {TARGET_FP_RATE})")
    
    # Verificação do Critério de Sucesso
    success = (avg_latency < TARGET_LATENCY_MS) and \
              (recall >= TARGET_RECALL) and \
              (fp_rate <= TARGET_FP_RATE) and \
              (avg_overhead <= TARGET_OVERHEAD_MS)
              
    if success:
        print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO: Detecção precisa em tempo real.")
    else:
        print("\n❌ CRITÉRIO DE SUCESSO NÃO ATINGIDO: Revisar otimizações de latência/detecção.")

if __name__ == "__main__":
    test_system()