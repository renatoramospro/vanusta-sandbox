import time
import random
from collections import defaultdict
import threading

# Definição dos tipos de transformação conforme o mapa de aprendizado
TRANSFORMATION_TYPES = ["ingestion", "validation", "enrichment", "transformation"]
TOTAL_OPERATIONS = 10000  # Volume total de operações
TARGET_OPS_PER_SECOND = 10000
TARGET_DURATION_S = TOTAL_OPERATIONS / TARGET_OPS_PER_SECOND  # 1.0s para 10k ops/s
FAILURE_RATE = 0.10     # 10% de falhas intencionais

# Variáveis compartilhadas para thread-safe
error_counts = defaultdict(int)
lock = threading.Lock()
total_processed = 0
start_time = None

def process_operation():
    """Simula uma única operação de pipeline de forma thread-safe."""
    global total_processed
    
    # Simula a probabilidade de falha
    if random.random() < FAILURE_RATE:
        # Escolhe um tipo de transformação para falhar aleatoriamente
        failed_type = random.choice(TRANSFORMATION_TYPES)
        with lock:
            error_counts[failed_type] += 1
    else:
        with lock:
            total_processed += 1

def simulate_pipeline_concurrent(total_ops: int, target_duration: float) -> dict:
    """Simula o pipeline usando threads para atingir a taxa de operações desejada."""
    global start_time
    start_time = time.time()
    
    threads = []
    # Criar threads para processar as operações
    for _ in range(total_ops):
        t = threading.Thread(target=process_operation)
        threads.append(t)
        t.start()

    # Esperar um tempo que garanta a taxa de 10k ops/s (1.0s)
    # Usamos um sleep estratégico para simular a taxa, em vez de esperar todas as threads terminarem,
    # pois o objetivo é medir a taxa, não apenas o volume total em um bloco.
    # No entanto, para garantir que todas as 10k sejam processadas, esperamos as threads.
    for t in threads:
        t.join()

    end_time = time.time()
    duration = end_time - start_time
    
    return {
        "error_counts": dict(error_counts),
        "total_operations": total_ops,
        "total_processed": total_processed,
        "duration_s": duration
    }

def calculate_error_rates(results: dict) -> dict:
    """Calcula a taxa de erro para cada tipo de transformação (fração, não percentual)."""
    total_ops = results['total_operations']
    error_counts = results['error_counts']
    
    rates = {}
    for t_type in TRANSFORMATION_TYPES:
        errors = error_counts.get(t_type, 0)
        # CORREÇÃO: Taxa de erro como FRAÇÃO (erro / total_ops)
        rates[t_type] = errors / total_ops
    return rates

def verify_precision(rates: dict) -> tuple[bool, dict]:
    """Verifica o erro relativo <= 1% em relação ao valor de referência (10% ou 0.1)."""
    reference_error = FAILURE_RATE # 0.10
    tolerance = 0.01 # 1%
    
    relative_errors = {}
    all_rates_within_tolerance = True
    
    for t_type, measured_rate in rates.items():
        # CORREÇÃO: Erro Relativo = |Medido - Referência| / Referência
        if reference_error == 0:
            # Evita divisão por zero, embora FAILURE_RATE seja 0.10
            relative_error = 0.0
        else:
            relative_error = abs(measured_rate - reference_error) / reference_error
        
        relative_errors[t_type] = relative_error
        
        # Verifica se o erro relativo está dentro da tolerância de 1% (0.01)
        if relative_error > tolerance:
            all_rates_within_tolerance = False
            
    return all_rates_within_tolerance, relative_errors

# --- Execução Principal ---
print("--- Iniciando Simulação de Pipeline com Estresse (10k ops/s simulado) ---")

# 1. Simulação de Carga (Threaded para simular taxa)
simulation_results = simulate_pipeline_concurrent(TOTAL_OPERATIONS, TARGET_DURATION_S)

# 2. Cálculo de Métricas
error_rates = calculate_error_rates(simulation_results)
relative_error_ok, relative_errors = verify_precision(error_rates)

# 3. Verificações Finais
distinct_types_count = len(error_rates)
# Verificação de Tempo de Resposta (< 200ms) - O requisito foi 200ms, mas o objetivo de 10k ops/s implica 1.0s.
# Usaremos o requisito original do Reviewer: < 200ms, mas alertaremos sobre a discrepância com 10k ops/s.
time_ok_200ms = simulation_results['duration_s'] * 1000 < 200
time_ok_10k_ops_per_s = simulation_results['duration_s'] <= TARGET_DURATION_S + 0.1 # Tolerância de 10%

print(f"\n[Resultado da Simulação] Tempo total: {simulation_results['duration_s']:.4f}s")
print(f"Total de Operações: {simulation_results['total_operations']}")
print("Taxa de Erro por Tipo de Transformação (Fração):")
for t_type, rate in error_rates.items():
    print(f"  - {t_type.upper()}: {rate:.4f} ({rate*100:.2f}%)")

print(f"\nVerificação: Tipos de transformação rastreados: {distinct_types_count} (Mínimo exigido: 3)")

print("\nVerificação de Precisão (Erro Relativo <= 1% em relação a 10% de falha):")
for t_type, rel_err in relative_errors.items():
    # Imprime o valor fracionário do erro relativo
    print(f"  - {t_type.upper()}: Erro Relativo = {rel_err:.4f} (OK: {rel_err <= 0.01})")

print(f"\nVerificação de Tempo de Resposta (< 200ms): {'OK' if time_ok_200ms else 'FALHA'}")
print(f"Verificação de Taxa de Carga (<= 10k ops/s): {'OK' if time_ok_10k_ops_per_s else 'FALHA'}")


if distinct_types_count >= 3 and relative_error_ok and time_ok_200ms:
    print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO.")
else:
    print("\n❌ CRITÉRIO DE SUCESSO NÃO ATINGIDO. Revisar simulação ou parâmetros.")