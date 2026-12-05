import random
import time
import sys

# Simulação de um fluxo de trabalho que consome memória
def process_transaction(transaction_id, base_memory_usage=50):
    # Simula alocação dinâmica de memória baseada em complexidade (variável)
    complexity_factor = random.uniform(0.8, 1.2)
    memory_used = int(base_memory_usage * complexity_factor)
    # Simula processamento (CPU)
    time.sleep(0.001)
    return memory_used

def run_simulation(num_transactions, target_load_percent=80):
    print(f"--- Iniciando Simulação de {num_transactions} transações sob carga simulada de {target_load_percent}% ---")
    
    total_memory_used = 0
    
    for i in range(num_transactions):
        # Simula a variação de demanda
        mem = process_transaction(i)
        total_memory_used += mem
        
    avg_memory_per_transaction = total_memory_used / num_transactions
    print(f"Total de transações: {num_transactions}")
    print(f"Uso médio de memória por transação (Baseline): {avg_memory_per_transaction:.2f} MB")
    return avg_memory_per_transaction

if __name__ == "__main__":
    # Usamos 100 transações para um teste rápido e reprodutível, 
    # pois 30 minutos de carga é inviável em um teste unitário.
    NUM_TXNS = 100 
    
    baseline = run_simulation(NUM_TXNS)
    
    # Teste de otimização hipotética (redução de 15%)
    target_reduction = baseline * 0.85
    print(f"Meta de otimização (15% de redução): {target_reduction:.2f} MB")

    # Verificação de sucesso (apenas conceitual neste protótipo)
    if baseline > 0:
        print("\nSimulação concluída. O próximo passo é implementar o mecanismo adaptativo para atingir a meta.")
