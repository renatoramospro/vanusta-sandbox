import numpy as np

# --- Configurações do Sistema Simulado ---
INPUT_SIZE = 10  # Exemplo: 10 classes/features simplificadas
SPIKE_THRESHOLD = 1.0
LEARNING_RATE = 0.01
NUM_TIMESTEPS = 10

# --- 1. Modelo SNN Simplificado (LIF) ---
def simulate_snn_inference(input_spikes):
    # Estado interno simplificado: potencial de membrana
    membrane_potential = np.zeros(INPUT_SIZE)
    
    for t in range(NUM_TIMESTEPS):
        # Atualização do potencial (simplificado)
        membrane_potential = membrane_potential + input_spikes[t] * LEARNING_RATE
        
        # Disparo de spike (reset)
        spikes_t = (membrane_potential >= SPIKE_THRESHOLD).astype(float)
        membrane_potential[spikes_t == 1] = 0.0
        
    # Saída: soma dos spikes (representação de classe)
    return np.sum(membrane_potential)

# --- 2. Ataque de Evasão (FGSM adaptado para spikes) ---
def generate_evasion_attack(clean_input):
    # Perturbação simples: inversão de um pequeno subconjunto de spikes
    perturbation = np.random.choice([0, 1], size=INPUT_SIZE, p=[0.9, 0.1])
    evasion_input = np.clip(clean_input + perturbation, 0, 1)
    return evasion_input

# --- 3. Mecanismo de Defesa (Detecção de Anomalias no Padrão de Spikes) ---
def detect_anomaly(input_spikes):
    # Defesa: Medir a entropia ou a uniformidade do padrão de spikes de entrada.
    # Ataques de evasão tendem a forçar padrões muito específicos/não naturais.
    # Usaremos a variância do padrão de entrada como proxy de anomalia.
    variance = np.var(input_spikes)
    # Limiar heurístico: se a variância for muito baixa/alta, é suspeito.
    return variance > 0.5

# --- Teste de Simulação ---
# Entrada limpa (padrão natural)
clean_input_spikes = np.random.rand(NUM_TIMESTEPS, INPUT_SIZE) * 0.2 
# Entrada atacada
evasion_input_spikes = generate_evasion_attack(clean_input_spikes)

# Teste de Defesa
is_attack_detected = detect_anomaly(evasion_input_spikes)

# Teste de Inferência (para verificar o impacto)
# Nota: Em um cenário real, a defesa atuaria antes da inferência.
# Aqui, apenas simulamos a detecção.
inference_clean = simulate_snn_inference(clean_input_spikes)
inference_evasion = simulate_snn_inference(evasion_input_spikes)

print(f"--- Simulação de Segurança Neuromórfica ---")
print(f"Ataque detectado pelo mecanismo de defesa: {is_attack_detected}")
print(f"Resultado de inferência (Limpa): {inference_clean:.2f}")
print(f"Resultado de inferência (Evasão): {inference_evasion:.2f}")

# Verificação do critério de sucesso (simulado):
# Se detectado, a taxa de sucesso do ataque é reduzida (idealmente a inferência evasiva falha).
if is_attack_detected:
    print("\nSUCESSO PARCIAL: Mecanismo de defesa ativado, mitigando o ataque.")
else:
    print("\nFALHA: Ataque não detectado.")