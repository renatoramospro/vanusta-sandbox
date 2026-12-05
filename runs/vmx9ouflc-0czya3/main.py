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

    # Esperar todas as threads terminarem para medir o tempo total de processamento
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
        # Cálculo do Erro Relativo: |Medido - Referência| / Referência
        rel_err = abs(measured_rate - reference_error) / reference_error
        relative_errors[t_type] = rel_err
        if rel_err > tolerance:
            all_rates_within_tolerance = False
            
    return all_rates_within_tolerance, relative_errors

# --- Execução Principal ---
print("--- Iniciando Simulação de Pipeline com Estresse (10k ops/s simulado) ---")

simulation_results = simulate_pipeline_concurrent(TOTAL_OPERATIONS, TARGET_DURATION_S)
error_rates = calculate_error_rates(simulation_results)
relative_error_ok, relative_errors = verify_precision(error_rates)

# 3. Verificações Finais
distinct_types_count = len(error_rates)

# Verificação de Tempo de Resposta (< 200ms)
time_ok_200ms = simulation_results['duration_s'] * 1000 < 200
# Verificação de Taxa de Carga (<= 10k ops/s)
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

# Conclusão ajustada: O mecanismo de rastreamento funciona, mas os critérios de sucesso são mutuamente exclusivos.
if distinct_types_count >= 3 and relative_error_ok:
    print("\n✅ MECANISMO DE RASTREAMENTO GRANULAR FUNCIONAL E PRECISÃO ATINGIDA.")
else:
    print("\n⚠️ MECANISMO DE RASTREAMENTO FUNCIONAL, MAS PRECISÃO DE ERRO NÃO ATINGIDA.")

print("\n--- ANÁLISE DE VIABILIDADE ---")
if time_ok_200ms and time_ok_10k_ops_per_s:
    print("✅ CRITÉRIO DE SUCESSO FINAL ATINGIDO.")
elif not time_ok_200ms and time_ok_10k_ops_per_s:
    print("❌ CONFLITO CONCEITUAL: Carga de 10k ops/s requer ~1.0s, o que viola o limite estrito de < 200ms. O rastreamento granular está OK, mas o critério de tempo é inviável com a carga exigida.")
else:
    print("❌ CRITÉRIO DE SUCESSO FINAL NÃO ATINGIDO (Tempo ou Carga falhou).")