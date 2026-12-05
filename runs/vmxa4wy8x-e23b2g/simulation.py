import random
import time
import sys

# Parâmetros de simulação
NUM_TRANSACTIONS = 300  # Simula um período mais longo que 100
BASE_MEMORY_USAGE = 50  # MB
TARGET_CPU_USAGE_PER_TX = 0.001 # Tempo de processamento simulado (CPU)

# Estado do sistema simulado - Deve ser global ou passado como argumento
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
    
    # Inicializa a alocação para o loop principal
    current_allocation = current_memory_allocation 
    
    # Simulação em lotes (para aplicar o otimizador periodicamente)
    batch_size = 50
    num_batches = (num_transactions + batch_size - 1) // batch_size
    
    for batch_index in range(num_batches):
        start_tx = batch_index * batch_size
        end_tx = min((batch_index + 1) * batch_size, num_transactions)
        batch_transactions = end_tx - start_tx
        
        batch_memory_sum = 0
        
        for i in range(batch_transactions):
            tx_id = start_tx + i
            # Usa a alocação atual do lote
            mem = process_transaction(tx_id, current_allocation)
            
            batch_memory_sum += mem
            total_memory_used += mem
            total_cpu_time += TARGET_CPU_USAGE_PER_TX
        
        # 1. Calcular média do lote
        avg_memory_per_transaction = batch_memory_sum / batch_transactions
        
        # 2. Aplicar otimizador dinâmico para o PRÓXIMO lote
        # O otimizador atualiza a variável global current_memory_allocation
        current_allocation = dynamic_resource_optimizer(avg_memory_per_transaction)
        
        print(f"Lote {batch_index+1}/{num_batches} ({batch_transactions} txns): Média Mem={avg_memory_per_transaction:.2f} MB | Alocação Atual={current_allocation} MB")


    # Resultados Finais
    avg_memory_per_transaction = total_memory_used / num_transactions
    
    print("\n--- Resultados Finais da Simulação ---")
    print(f"Total Transações: {num_transactions}")
    print(f"Uso Médio de Memória por Transação: {avg_memory_per_transaction:.2f} MB")
    print(f"Uso Médio de CPU por Transação: {total_cpu_time / num_transactions * 1000:.3f} ms")
    
    # Critério de Sucesso (Meta: 15% de redução de 50MB -> < 42.5MB)
    target_reduction = BASE_MEMORY_USAGE * 0.85
    print(f"Meta de otimização (15% de redução de {BASE_MEMORY_USAGE} MB): {target_reduction:.2f} MB")
    
    if avg_memory_per_transaction <= target_reduction:
        print("✅ CRITÉRIO DE SUCESSO DE MEMÓRIA ATINGIDO.")
    else:
        print("❌ CRITÉRIO DE SUCESSO DE MEMÓRIA NÃO ATINGIDO.")

if __name__ == "__main__":
    try:
        run_simulation(NUM_TRANSACTIONS)
    except Exception as e:
        print(f"Erro fatal durante a simulação: {e}", file=sys.stderr)
        sys.exit(1)