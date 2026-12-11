import random

# Parâmetros da simulação
N_CYCLES = 10000
INJECTION_RATE_RANDOM = 0.10  # 10% de chance de injeção aleatória
INJECTION_RATE_SYSTEMATIC = 0.0  # Falha sistemática é forçada no cenário
TARGET_BER_REDUCTION = 0.95
MAX_FALSE_POSITIVE_RATE = 0.01

def simulate_neuron_state(cycle):
    """Estado correto do neurônio (0 ou 1)."""
    return cycle % 2

def inject_fault_random(state):
    """Simula impacto de partícula alfa (inversão de bit) aleatório."""
    if random.random() < INJECTION_RATE_RANDOM:
        return 1 - state
    return state

def inject_fault_systematic(state):
    """Simula falha sistemática (ex: ataque ou falha de barramento)."""
    # Neste cenário, todas as cópias falham juntas se a condição for verdadeira
    return 1 - state # Inversão forçada para testar a falha do TMR

def tmr_voter(s1, s2, s3):
    """Votação TMR (maioria) - Lógica correta."""
    return 1 if (s1 + s2 + s3) >= 2 else 0

def run_simulation_adversarial():
    total_errors_observed = 0
    total_systematic_failures = 0
    
    for cycle in range(N_CYCLES):
        true_state = simulate_neuron_state(cycle)
        
        # Cenário de Teste: Injeção Sistemática (Adversarial)
        # Forçamos a falha sistemática em 10% dos ciclos para teste
        is_systematic_attack = (cycle % 10 == 0) 
        
        if is_systematic_attack:
            # Todas as cópias falham juntas
            s1_faulty = inject_fault_systematic(true_state)
            s2_faulty = s1_faulty
            s3_faulty = s1_faulty
            total_systematic_failures += 1
        else:
            # Cenário Aleatório (como antes)
            s1_faulty = inject_fault_random(true_state)
            s2_faulty = inject_fault_random(true_state)
            s3_faulty = inject_fault_random(true_state)
        
        # Mitigação (TMR)
        corrected_state = tmr_voter(s1_faulty, s2_faulty, s3_faulty)
        
        # Detecção de Erro
        if corrected_state != true_state:
            total_errors_observed += 1
            
    # Cálculo de BER (considerando todos os ciclos)
    actual_ber = total_errors_observed / N_CYCLES
    
    print(f"--- Resultados da Simulação Adversarial ---")
    print(f"Total de Ciclos: {N_CYCLES}")
    print(f"Ciclos com Falha Sistemática Forçada: {total_systematic_failures}")
    print(f"Erros Totais Observados (incluindo sistemáticos): {total_errors_observed}")
    print(f"BER Observado: {actual_ber:.4f}")

    # Verificação de Segurança: TMR falha se falha for sistemática
    if total_systematic_failures > 0 and actual_ber > 0.0:
        print("\nAVISO DE SEGURANÇA: TMR FALHOU em mitigar falhas sistemáticas/adversariais.")
    else:
        print("\nVERIFICAÇÃO DE SEGURANÇA: TMR manteve a integridade sob falhas sistemáticas (ou não houve falhas sistemáticas).")

if __name__ == "__main__":
    run_simulation_adversarial()