import random
import copy

# --- Alvo Simulado ---
# Simula uma função com dois caminhos de execução (ramo A e ramo B)
def target_function(data: bytes) -> tuple[bool, str]:
    """Retorna (ramo_a_atingido, mensagem)"""
    if len(data) > 5 and data[0] == 0xAA:
        # Ramo A: Condição específica atendida
        return (True, "Ramo A executado")
    else:
        # Ramo B: Caminho padrão
        return (False, "Ramo B executado")

# --- Simulação de Cobertura ---
# Mapeia inputs para os ramos que atingiram.
# Em um ambiente real, isso seria feito por um instrumentador (e.g., gcov, DynamoRIO).
coverage_map = {}

def instrument_and_check(input_data: bytes) -> tuple[bool, bool]:
    """Simula a execução do alvo e coleta feedback de cobertura."""
    ramo_a, msg = target_function(input_data)
    
    # Simulação de detecção de falha (ex: se o input for exatamente b'\x00' * 10)
    is_crash = (input_data == b'\x00' * 10)
    
    # Atualiza o mapa de cobertura
    if input_data not in coverage_map:
        coverage_map[input_data] = {'ramo_a': False, 'ramo_b': False}
    
    coverage_map[input_data]['ramo_a'] = ramo_a
    coverage_map[input_data]['ramo_b'] = not ramo_a
    
    return is_crash, ramo_a

# --- Motor de Fuzzing Guiado por Cobertura ---
def run_fuzzer(initial_input: bytes, budget: int):
    current_input = initial_input
    
    # Baseline: Fuzzing Aleatório (para comparação)
    random_coverage = set()
    for _ in range(budget // 2):
        random_input = bytes([random.randint(0, 255) for _ in range(10)])
        _, ramo_a = instrument_and_check(random_input)
        random_coverage.add(ramo_a)

    # Fuzzing Guiado por Cobertura
    guided_coverage = set()
    crash_found = False
    
    for i in range(budget // 2):
        # 1. Mutação: Inverter um byte aleatório
        mutated_input = bytearray(current_input)
        idx = random.randint(0, len(current_input) - 1)
        mutated_input[idx] = (mutated_input[idx] ^ 0xFF) & 0xFF
        mutated_input = bytes(mutated_input)
        
        # 2. Execução e Feedback
        is_crash, ramo_a = instrument_and_check(mutated_input)
        
        if is_crash:
            print(f"\n[!!! FALHA DETECTADA !!!] Input: {mutated_input.hex()}")
            crash_found = True
            break
        
        guided_coverage.add(ramo_a)
        
        # 3. Priorização: Selecionar o input que abriu um novo ramo
        if ramo_a not in guided_coverage:
            current_input = mutated_input
        else:
            # Se não abriu novo ramo, continua mutando o último input promissor
            current_input = mutated_input
            
    # --- Relatório de Resultados ---
    print("\n--- Relatório de Fuzzing ---")
    print(f"Budget total de execuções: {budget}")
    print(f"Fuzzing Aleatório Cobertura (Ramos A/B): {len(random_coverage)} / 2")
    print(f"Fuzzing Guiado Cobertura (Ramos A/B): {len(guided_coverage)} / 2")
    
    # Critério de sucesso simulado: Cobertura guiada >= 1.3 * Cobertura aleatória
    # Como temos apenas 2 ramos possíveis (True/False), a cobertura máxima é 2.
    # Se aleatório atingiu 1, guiado deve atingir >= 1.3 (ou seja, 2).
    
    if len(guided_coverage) >= 1.3 * len(random_coverage) and len(guided_coverage) == 2:
        print("✅ Critério de Cobertura (1.3x) atingido (Cobertura máxima alcançada).")
    elif len(guided_coverage) == 2 and len(random_coverage) < 2:
        print("✅ Cobertura máxima alcançada, superando a aleatória.")
    else:
        print("❌ Critério de Cobertura não atingido.")
        
    if crash_found:
        print("✅ Detecção de falha automática bem-sucedida.")
    else:
        print("⚠️ Nenhuma falha simulada detectada dentro do orçamento.")

# --- Execução ---
INITIAL_INPUT = b'\x01' * 10
BUDGET = 10000 # Usando um budget fixo conforme sugerido pelo Arquiteto
run_fuzzer(INITIAL_INPUT, BUDGET)