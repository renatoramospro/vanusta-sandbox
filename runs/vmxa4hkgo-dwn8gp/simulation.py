import random
import time
import sys

# Parâmetros de simulação
NUM_TRANSACTIONS = 300  # Simula um período mais longo que 100
BASE_MEMORY_USAGE = 50  # MB
TARGET_CPU_USAGE_PER_TX = 0.001 # Tempo de processamento simulado (CPU)

# Estado do sistema simulado
current_memory_allocation = BASE_MEMORY_USAGE

# Simulação de um fluxo de trabalho que consome memória e CPU
def process_transaction(transaction_id, current_allocation):
    # Simula alocação dinâmica: a complexidade agora é limitada pela alocação atual
    complexity_factor = random.uniform(0.8, 1.1)
    memory_used = int(current_allocation * complexity_factor)
    
    # Simula processamento (CPU)
    time.sleep(TARGET_CPU_USAGE_PER_TX)
    
    return memory_used

def dynamic_resource_optimizer(avg_memory_last_batch, target_reduction_factor=0.85):
    """
    Mecanismo de otimização adaptativa: reduz a alocação se o uso estiver estável 
    e acima da meta de redução.
    """
    global current_memory_allocation
    
    # Se o uso médio estiver acima da meta, tentamos reduzir a alocação para o próximo lote
    if avg_memory_last_batch > (BASE_MEMORY_USAGE * target_reduction_factor):
        # Reduzimos a alocação em 5% se a meta não foi atingida
        new_allocation = int(current_memory_allocation * 0.95)
        # Garantimos que não caia abaixo de um mínimo razoável
        current_memory_allocation = max(new_allocation, BASE_MEMORY_USAGE * 0.7)
        return current_memory_allocation
    else:
        # Se a meta foi atingida, mantemos a alocação otimizada ou a base
        return current_memory_allocation

def run_simulation(num_transactions):
    print(f"--- Iniciando Simulação de {num_transactions} transações sob carga sustentada ---")
    
    total_memory_used = 0
    total_cpu_time = 0
    
    # Simulação em lotes para permitir a otimização dinâmica
    batch_size = 50
    
    for i in range(0, num_transactions, batch_size):
        batch_txns = min(batch_size, num_transactions - i)
        batch_memory_sum = 0
        batch_cpu_sum = 0
        
        # 1. Processamento do lote com a alocação atual
        for j in range(batch_txns):
            mem = process_transaction(i + j, current_memory_allocation)
            batch_memory_sum += mem
            batch_cpu_sum += TARGET_CPU_USAGE_PER_TX
        
        total_memory_used += batch_memory_sum
        total_cpu_time += batch_cpu_sum
        
        # 2. Avaliação e Otimização (após cada lote)
        avg_memory_batch = batch_memory_sum / batch_txns
        current_memory_allocation = dynamic_resource_optimizer(avg_memory_batch)
        
        # Feedback de otimização
        print(f"Lote {i//batch_size + 1}: Memédia={avg_memory_batch:.2f} MB | Alocação Atual={current_memory_allocation} MB")


    avg_memory_per_transaction = total_memory_used / num_transactions
    avg_cpu_per_transaction = total_cpu_time / num_transactions
    
    print("\n--- Resultados Finais ---")
    print(f"Total de transações: {num_transactions}")
    print(f"Uso médio de memória por transação (Baseline/Otimizado): {avg_memory_per_transaction:.2f} MB")
    print(f"Uso médio de CPU por transação (Tempo): {avg_cpu_per_transaction:.4f} s")
    
    # Verificação de sucesso (Meta: 15% de redução de memória)
    target_reduction = BASE_MEMORY_USAGE * 0.85
    print(f"Meta de otimização (15% de redução de {BASE_MEMORY_USAGE} MB): {target_reduction:.2f} MB")
    
    if avg_memory_per_transaction <= target_reduction:
        print("✅ CRITÉRIO DE SUCESSO DE MEMÓRIA ATINGIDO.")
    else:
        print("❌ CRITÉRIO DE SUCESSO DE MEMÓRIA NÃO ATINGIDO.")

if __name__ == "__main__":
    run_simulation(NUM_TRANSACTIONS)