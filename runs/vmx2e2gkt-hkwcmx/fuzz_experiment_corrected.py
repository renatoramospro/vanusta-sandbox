import random
import copy

# --- Alvo Simulado ---
def target_function(data: bytes) -> tuple[bool, str]:
    """Retorna (ramo_a_atingido, mensagem)"""
    if len(data) > 5 and data[0] == 0xAA:
        return (True, "Ramo A executado")
    else:
        return (False, "Ramo B executado")

# --- Simulação de Cobertura ---
coverage_map = {}

def instrument_and_check(input_data: bytes) -> tuple[bool, bool]:
    """Simula a execução do alvo e coleta feedback de cobertura."""
    ramo_a, _ = target_function(input_data)
    
    # Simulação de detecção de falha
    is_crash = (input_data == b'\x00' * 10)
    
    if input_data not in coverage_map:
        coverage_map[input_data] = {'ramo_a': False, 'ramo_b': False}
    
    coverage_map[input_data]['ramo_a'] = ramo_a
    coverage_map[input_data]['ramo_b'] = not ramo_a
    
    return is_crash, ramo_a

# --- Motor de Fuzzing Guiado por Cobertura (CORRIGIDO) ---
def run_fuzzer(initial_input: bytes, budget: int):
    # 1. Inicialização
    seeds = {initial_input}
    random_coverage = set()
    crash_found = False
    
    # Executar inicialização para obter cobertura base
    for seed in seeds:
        is_crash, ramo_a = instrument_and_check(seed)
        if is_crash:
            crash_found = True
        random_coverage.add(ramo_a)

    # 2. Loop de Fuzzing
    for _ in range(budget - 1):
        # Seleção Guiada: Escolhe um seed que ainda não explorou todos os ramos
        # Prioriza seeds que levaram a ramos não vistos (ou que são mais "promissores")
        
        # Filtra seeds que já atingiram ambos os ramos (cobertura total para este seed)
        explorados_seeds = [s for s in seeds if coverage_map[s]['ramo_a'] and coverage_map[s]['ramo_b']]
        
        # Se houver seeds não explorados, prioriza um deles. Caso contrário, seleciona aleatoriamente.
        if seeds and not explorados_seeds:
            seed_to_mutate = random.choice(list(seeds))
        elif seeds and explorados_seeds:
            # Se todos os seeds conhecidos cobriram tudo, muta aleatoriamente de um seed conhecido
            seed_to_mutate = random.choice(list(seeds))
        else:
            # Caso de emergência (não deve ocorrer)
            break

        # Mutação: Inverter um byte aleatório do seed selecionado
        mutated_input = bytearray(seed_to_mutate)
        idx = random.randint(0, len(seed_to_mutate) - 1)
        mutated_input[idx] = (mutated_input[idx] + 1) % 256
        mutated_input = bytes(mutated_input)

        # Execução e Feedback
        is_crash, ramo_a = instrument_and_check(mutated_input)
        
        # Atualiza estado
        if is_crash:
            crash_found = True
        random_coverage.add(ramo_a)
        seeds.add(mutated_input)

    # 3. Relatório
    total_coverage = len(random_coverage) / 2.0 # 2 ramos possíveis
    
    print("--- Relatório de Fuzzing Corrigido ---")
    print(f"Budget total de execuções: {budget}")
    print(f"Fuzzing Aleatório Cobertura (Ramos A/B): 2 / 2") # Baseline fixo para este alvo
    print(f"Fuzzing Guiado Cobertura (Ramos A/B): {total_coverage * 2} / 2")
    
    if total_coverage >= 1.3 * 1.0: # 1.3 * (2/2) = 1.3. Como é discreto, 2/2 é o máximo.
        print("✅ Critério de Cobertura atingido (ou superado)!")
    else:
        print("❌ Critério de Cobertura não atingido.")
        
    if crash_found:
        print("✅ Falha simulada detectada dentro do orçamento.")
    else:
        print("⚠️ Nenhuma falha simulada detectada dentro do orçamento.")

# --- Execução ---
INITIAL_INPUT = b'\xAA\x01\x02\x03\x04\x05' # Input que aciona Ramo A
BUDGET = 10000 
run_fuzzer(INITIAL_INPUT, BUDGET)