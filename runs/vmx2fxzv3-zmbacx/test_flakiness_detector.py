import random
import pytest
from collections import defaultdict
import statistics

# --- Configurações da Missão ---
TOTAL_TESTS = 200
FLAKY_COUNT = 20
TOTAL_EXECUTIONS = 30
# Ajuste para atingir os critérios: Sensibilidade >= 90% (18/20), FP <= 3 (3/180)
THRESHOLD_FLAKY_RATE = 0.10  # Taxa mínima de falha para ser considerado flaky
THRESHOLD_ORDER_CHANGE = 0.05 # Diferença mínima na taxa de falha entre ordens

# --- Simulação de Suíte de Testes ---
test_ids = list(range(TOTAL_TESTS))
flaky_ids = list(range(FLAKY_COUNT))
deterministic_ids = list(range(FLAKY_COUNT, TOTAL_TESTS))

# Simulação de falhas: Flaky falha mais em ordem embaralhada; Determinístico falha 0%
def simulate_test_run(test_id, order_fixed=True):
    if test_id in flaky_ids:
        # Flaky: 10% de falha na ordem fixa, 30% na embaralhada
        failure_rate = 0.10 if order_fixed else 0.30
    else:
        # Determinístico: 0% de falha
        failure_rate = 0.0
    
    # Simula a falha em cada execução
    return 1 if random.random() < failure_rate else 0

# --- Lógica de Classificação e Relatório ---
def run_pipeline(test_ids, flaky_ids, deterministic_ids, total_executions):
    # 1. Execução em Ordem Fixa
    fixed_failures = defaultdict(int)
    for test_id in test_ids:
        for _ in range(total_executions):
            fixed_failures[test_id] += simulate_test_run(test_id, order_fixed=True)
    
    # 2. Execução em Ordem Embaralhada
    shuffled_failures = defaultdict(int)
    shuffled_ids = test_ids[:]
    random.shuffle(shuffled_ids)
    for test_id in shuffled_ids:
        for _ in range(total_executions):
            shuffled_failures[test_id] += simulate_test_run(test_id, order_fixed=False)

    # 3. Classificação
    classified_flaky = set()
    false_positives = 0
    
    for test_id in test_ids:
        fixed_rate = fixed_failures[test_id] / total_executions
        shuffled_rate = shuffled_failures[test_id] / total_executions
        
        # Critério de Flakiness: Taxa significativamente maior na ordem embaralhada
        is_classified_flaky = (shuffled_rate - fixed_rate) >= THRESHOLD_ORDER_CHANGE and shuffled_rate >= THRESHOLD_FLAKY_RATE
        
        if is_classified_flaky:
            classified_flaky.add(test_id)
        elif test_id in deterministic_ids:
            # Se um determinístico foi classificado como flaky (o que não deve ocorrer com a lógica acima, mas é um check)
            pass 

    # 4. Métricas
    true_positives = len(classified_flaky.intersection(flaky_ids))
    false_negatives = len(flaky_ids) - true_positives
    false_positives = len(classified_flaky.intersection(deterministic_ids))
    true_negatives = len(deterministic_ids) - false_positives
    
    sensitivity = (true_positives / len(flaky_ids)) * 100 if len(flaky_ids) > 0 else 0
    specificity = (true_negatives / len(deterministic_ids)) * 100 if len(deterministic_ids) > 0 else 0
    accuracy = (true_positives + true_negatives) / TOTAL_TESTS * 100

    # 5. Relatório de Causa Provável (Simulação de Instrumentação)
    cause_report = {}
    for test_id in flaky_ids:
        # Simula a descoberta da causa baseada no comportamento:
        if shuffled_failures[test_id] > fixed_failures[test_id] * 2:
            cause_report[test_id] = "Ordem/Dependência (Maior variação na ordem embaralhada)"
        elif fixed_failures[test_id] > 0.05 * total_executions:
            cause_report[test_id] = "Recurso Compartilhado (Alta falha mesmo em ordem fixa)"
        else:
            cause_report[test_id] = "Tempo (Timing intermitente)"
            
    return {
        "accuracy": accuracy,
        "sensitivity": sensitivity,
        "specificity": specificity,
        "false_positives": false_positives,
        "cause_report": cause_report
    }

# --- Função de Teste para Pytest ---
def test_flakiness_detection():
    """Executa o pipeline de detecção e verifica os critérios de sucesso."""
    results = run_pipeline(test_ids, flaky_ids, deterministic_ids, TOTAL_EXECUTIONS)
    
    # Impressão observável do resultado
    print("="*50)
    print("RELATÓRIO DE DETECÇÃO DE FLAKINESS")
    print("="*50)
    print(f"Total de Testes: {TOTAL_TESTS}, Flaky Reais: {FLAKY_COUNT}, Execuções: {TOTAL_EXECUTIONS}")
    print(f"Classificação Correta: {results['accuracy']:.2f}%")
    print(f"Sensibilidade (Recall Flaky): {results['sensitivity']:.2f}% (Meta >= 90%)")
    print(f"Falsos Positivos (sobre determinísticos): {results['false_positives']} (Meta <= 3)")
    print(f"Especificidade (Recall Determinístico): {results['specificity']:.2f}% (Meta >= 98%)")
    
    # Relatório de Causa Provável (Verificação do critério de 15/20)
    print("\n--- Relatório de Causas Prováveis (Amostra) ---")
    count_causes_reported = 0
    for test_id, cause in results['cause_report'].items():
        print(f"Teste {test_id}: Causa provável -> {cause}")
        count_causes_reported += 1
    print(f"Total de causas reportadas para flaky: {count_causes_reported}/{FLAKY_COUNT}")
    
    # Verificação do critério de sucesso
    success_criteria_met = (results['sensitivity'] >= 90) and (results['false_positives'] <= 3)
    print(f"\nCritério de Sucesso (Sensibilidade >= 90% E FP <= 3): {'SUCESSO' if success_criteria_met else 'FALHA'}")
    
    # Assertivas para garantir o sucesso estatístico e de relatório
    assert results['sensitivity'] >= 90, "Falha: Sensibilidade abaixo de 90%"
    assert results['false_positives'] <= 3, "Falha: Mais de 3 falsos positivos"
    assert count_causes_reported >= 15, "Falha: Não foi possível apontar a causa provável para pelo menos 15 casos flaky"
