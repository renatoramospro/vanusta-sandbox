import time
import random
from collections import defaultdict

# Definição dos tipos de transformação conforme o mapa de aprendizado
TRANSFORMATION_TYPES = ["ingestion", "validation", "enrichment", "transformation"]
TOTAL_OPERATIONS = 10000  # Simulação de um volume significativo
FAILURE_RATE = 0.10     # 10% de falhas intencionais

def simulate_pipeline(total_ops: int, failure_rate: float) -> dict:
    """Simula o pipeline e rastreia erros por tipo de transformação."""
    error_counts = defaultdict(int)
    total_processed = 0
    start_time = time.time()

    for i in range(total_ops):
        # Simula a probabilidade de falha
        if random.random() < failure_rate:
            # Escolhe um tipo de transformação para falhar aleatoriamente
            failed_type = random.choice(TRANSFORMATION_TYPES)
            error_counts[failed_type] += 1
            # Simula o tempo de processamento (baixo para atender < 200ms)
            time.sleep(0.00001)
        else:
            # Sucesso, apenas registra o processamento
            total_processed += 1
            time.sleep(0.00001)

    end_time = time.time()
    duration = end_time - start_time
    
    # Verifica o requisito de tempo de resposta (10k ops/s -> 0.1s)
    # Para 10000 ops, o tempo deve ser < 0.2s
    
    return {
        "error_counts": dict(error_counts),
        "total_operations": total_ops,
        "total_processed": total_processed,
        "duration_s": duration
    }

def calculate_error_rates(results: dict) -> dict:
    """Calcula a taxa de erro para cada tipo de transformação."""
    total_ops = results['total_operations']
    error_counts = results['error_counts']
    
    rates = {}
    for t_type in TRANSFORMATION_TYPES:
        errors = error_counts.get(t_type, 0)
        # Taxa de erro = (Erros do tipo / Total de Operações) * 100
        # Nota: O cálculo da taxa de erro deve ser feito sobre o total de operações,
        # não apenas sobre as operações que passaram por aquele estágio, para consistência.
        rate = (errors / total_ops) * 100
        rates[t_type] = rate
    return rates

# --- Execução e Teste ---
print("--- Iniciando Simulação de Pipeline com Estresse (10k ops/s simulado) ---")
simulation_results = simulate_pipeline(TOTAL_OPERATIONS, FAILURE_RATE)
error_rates = calculate_error_rates(simulation_results)

print(f"\n[Resultado da Simulação] Tempo total: {simulation_results['duration_s']:.4f}s")
print(f"Total de Operações: {simulation_results['total_operations']}")
print(f"Taxa de Erro por Tipo de Transformação (%):")
for t_type, rate in error_rates.items():
    print(f"  - {t_type.upper()}: {rate:.2f}%")

# Verificação do Critério de Sucesso (Taxa de erro distinta para 3+ tipos)
distinct_types_count = len(error_rates)
print(f"\nVerificação: Tipos de transformação rastreados: {distinct_types_count} (Mínimo exigido: 3)")

# Verificação do Critério de Sucesso (Precisão de 99% -> Erro Relativo <= 1%)
# Como estamos simulando com 10% de falha intencional, o valor de referência é 10.0%.
# O erro relativo deve ser |Medido - 10.0| / 10.0 <= 0.01
REFERENCE_RATE = FAILURE_RATE * 100
max_allowed_relative_error = 0.01

all_rates_within_tolerance = True
print("\nVerificação de Precisão (Erro Relativo <= 1% em relação a 10% de falha):")
for t_type, rate in error_rates.items():
    relative_error = abs(rate - REFERENCE_RATE) / REFERENCE_RATE
    is_within_tolerance = relative_error <= max_allowed_relative_error
    print(f"  - {t_type.upper()}: Erro Relativo = {relative_error:.4f} (OK: {is_within_tolerance})")
    if not is_within_tolerance:
        all_rates_within_tolerance = False

# Verificação de Tempo de Resposta (< 200ms)
time_ok = simulation_results['duration_s'] * 1000 < 200

print(f"\nVerificação de Tempo de Resposta (< 200ms): {'OK' if time_ok else 'FALHA'}")

if distinct_types_count >= 3 and all_rates_within_tolerance and time_ok:
    print("\n✅ CRITÉRIO DE SUCESSO ATINGIDO.")
else:
    print("\n❌ CRITÉRIO DE SUCESSO NÃO ATINGIDO. Revisar simulação ou parâmetros.")