import time
import random

# Configurações
FLOW_TABLE_SIZE = 100
SLOW_RATE_ATTACK_RATE = 10  # Pacotes/segundo (abaixo do limiar de 500)
ATTACK_DURATION = 15 # Segundos
MAX_FLOWS_TO_INSERT = FLOW_TABLE_SIZE

def simulate_slow_rate_attack():
    print("--- Iniciando Simulação de Ataque de Baixa Taxa (Slow-Rate) ---")
    flow_table_usage = 0
    start_time = time.time()
    
    while flow_table_usage < MAX_FLOWS_TO_INSERT and (time.time() - start_time) < ATTACK_DURATION:
        # Simula um pacote que exige inserção de nova regra de fluxo
        time.sleep(1 / SLOW_RATE_ATTACK_RATE)
        flow_table_usage += 1
        print(f"Tempo: {time.time() - start_time:.2f}s | Fluxos na Tabela: {flow_table_usage}/{MAX_FLOWS_TO_INSERT}")
    
    end_time = time.time()
    print(f"\n--- Simulação Concluída ---")
    print(f"Tempo total para saturação: {end_time - start_time:.2f}s")
    if flow_table_usage >= MAX_FLOWS_TO_INSERT:
        print("Resultado: Saturação da tabela de fluxo alcançada sem exceder o limiar de pacotes/s (500 p/s).")
    else:
        print("Resultado: Ataque interrompido antes da saturação.")

if __name__ == "__main__":
    simulate_slow_rate_attack()