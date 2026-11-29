import random
from collections import defaultdict

# --- Configurações da Missão ---
TOTAL_TESTS = 200
FLAKY_COUNT = 20
TOTAL_EXECUTIONS = 30
THRESHOLD_FLAKY_RATE = 0.10  # Taxa mínima de falha para ser considerado flaky
THRESHOLD_ORDER_CHANGE = 0.05 # Diferença mínima na taxa de falha entre ordens para indicar dependência/flakiness

# --- Simulação de Suíte de Testes ---
# 0 a 19 são flaky; 20 a 199 são determinísticos
test_ids = list(range(TOTAL_TESTS))
flaky_ids = list(range(FLAKY_COUNT))
deterministic_ids = list(range(FLAKY_COUNT, TOTAL_TESTS))

# Função que simula a execução de um teste
def execute_test(test_id, execution_order_fixed=True):
    """Simula falha: Flaky falha com probabilidade maior em ordem embaralhada."""
    if test_id in flaky_ids:
        # Flaky: Falha com 30% de chance na ordem fixa, 60% na embaralhada
        if execution_order_fixed:
            return random.random() < 0.30
        else:
            return random.random() < 0.60
    else:
        # Determinístico: Nunca falha
        return False

# --- Pipeline de Execução ---
def run_pipeline():
    print("--- Iniciando Pipeline de Detecção de Flakiness ---")
    
    # 1. Execução em Ordem Fixa
    fixed_results = defaultdict(int)
    for _ in range(TOTAL_EXECUTIONS):
        # Executa em ordem sequencial (0, 1, 2, ...)
        for test_id in test_ids:
            if execute_test(test_id, execution_order_fixed=True):
                fixed_results[test_id] += 1
    
    # 2. Execução em Ordem Embaralhada
    shuffled_ids = test_ids[:]
    random.shuffle(shuffled_ids)
    shuffled_results = defaultdict(int)
    for _ in range(TOTAL_EXECUTIONS):
        # Executa em ordem aleatória
        for test_id in shuffled_ids:
            if execute_test(test_id, execution_order_fixed=False):
                shuffled_results[test_id] += 1

    # --- Análise e Classificação ---
    classification = {}
    total_correctly_classified = 0
    false_positives = 0
    
    print("\n--- Resultados da Análise ---")
    
    for test_id in test_ids:
        fixed_failures = fixed_results[test_id] / TOTAL_EXECUTIONS
        shuffled_failures = shuffled_results[test_id] / TOTAL_EXECUTIONS
        
        # Classificação: Flaky se a taxa de falha for significativamente maior na ordem embaralhada
        is_classified_flaky = (shuffled_failures - fixed_failures) > THRESHOLD_ORDER_CHANGE
        
        # Verificação de acerto (Ground Truth: 0-19 são flaky)
        is_truly_flaky = test_id in flaky_ids
        
        classification[test_id] = {
            "is_flaky": is_truly_flaky,
            "classified_flaky": is_classified_flaky,
            "fixed_rate": fixed_failures,
            "shuffled_rate": shuffled_failures
        }
        
        # Contagem de acertos e falsos positivos
        if is_truly_flaky == is_classified_flaky:
            total_correctly_classified += 1
        else:
            if not is_truly_flaky and is_classified_flaky:
                false_positives += 1
                
    # --- Relatório Final ---
    accuracy = (total_correctly_classified / TOTAL_TESTS) * 100
    sensitivity = (total_correctly_classified / FLAKY_COUNT) * 100 if FLAKY_COUNT > 0 else 0
    specificity = ((TOTAL_TESTS - false_positives) / (TOTAL_TESTS - FLAKY_COUNT)) * 100 if (TOTAL_TESTS - FLAKY_COUNT) > 0 else 0
    
    print(f"Total de Testes: {TOTAL_TESTS}")
    print(f"Flaky Reais: {FLAKY_COUNT}")
    print(f"Classificação Correta: {total_correctly_classified}/{TOTAL_TESTS} ({accuracy:.2f}%)")
    print(f"Sensibilidade (Recall Flaky): {sensitivity:.2f}% (Meta >= 90%)")
    print(f"Falsos Positivos (sobre determinísticos): {false_positives} (Meta <= 3)")
    print(f"Especificidade (Recall Determinístico): {specificity:.2f}% (Meta >= 98%)")

    # Verificação do critério de sucesso
    success_criteria_met = (sensitivity >= 90) and (false_positives <= 3)
    print(f"\nCritério de Sucesso (Sensibilidade >= 90% E FP <= 3): {'SUCESSO' if success_criteria_met else 'FALHA'}")

if __name__ == "__main__":
    run_pipeline()