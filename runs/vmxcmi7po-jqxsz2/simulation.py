import time
import random

# Configurações do sistema
DEADLINE_MS = 10  # Deadline de ciclo de controle (10ms)
CRITICAL_TASK_PERIOD = 10  # Tarefa crítica a rodar a cada 10ms
ATTACK_RATE = 100  # Requisições/segundo (1 requisição a cada 10ms)
MAX_LATENCY_ALLOWED = 5 # Restrição de latência da mitigação (5ms)

# Simulação de um RTOS simples e um mecanismo de Rate Limiting
class RTOSSimulator:
    def __init__(self):
        self.context_switch_overhead = 0.5  # Overhead de context switch em ms
        self.critical_task_deadline_misses = 0
        self.total_cycles = 0

    def process_cycle(self, is_attack_request):
        start_time = time.time()
        
        # 1. Simulação de Context Switch (O custo do scheduler)
        # Se houver muitas requisições de ataque, o scheduler é forçado a trocar mais
        if is_attack_request:
            # Simula a interrupção causada pelo ataque
            time.sleep(0.001) # Pequeno atraso simulando processamento de requisição
            self.context_switch_overhead += 0.1 # Aumento do overhead devido à sobrecarga
        
        # 2. Execução da Tarefa Crítica (Processamento real)
        processing_time = 1.0 # Tempo de processamento da lógica de controle (1ms)
        time.sleep(processing_time / 1000.0)

        # 3. Verificação de Deadline
        elapsed_time = (time.time() - start_time) * 1000
        self.total_cycles += 1
        
        if elapsed_time > DEADLINE_MS:
            self.critical_task_deadline_misses += 1
        
        # 4. Verificação da Restrição de Latência (Mitigação)
        # A latência total deve ser controlada. Se o overhead for muito alto, falhamos.
        if self.context_switch_overhead > MAX_LATENCY_ALLOWED:
             print(f"ALERTA: Latência de mitigação ({self.context_switch_overhead:.2f}ms) excedeu o limite de {MAX_LATENCY_ALLOWED}ms.")
             return False
        return True

# --- Simulação do Ataque ---
simulator = RTOSSimulator()
cycles_to_run = 100 # Simular 100 ciclos de controle (1 segundo)
attack_count = 0

print("--- Iniciando Simulação de DoS (100 req/s) ---")

for i in range(cycles_to_run):
    # Simula a chegada de requisições de ataque (100% de taxa)
    is_attack = random.random() < 0.95 # 95% de chance de ser requisição de ataque
    
    # Executa o ciclo de controle
    success = simulator.process_cycle(is_attack)
    
    if success:
        attack_count += 1

# --- Resultados Finais ---
failure_rate = (simulator.critical_task_deadline_misses / simulator.total_cycles) * 100
print("\n--- Relatório de Resultados ---")
print(f"Total de Ciclos Executados: {simulator.total_cycles}")
print(f"Ciclos com Falha de Deadline: {simulator.critical_task_deadline_misses}")
print(f"Taxa de Falha do Sistema: {failure_rate:.2f}%")

# Critério de Sucesso: Taxa de falha < 5% (95% de sucesso)
if failure_rate < 5.0:
    print("\nSUCESSO: O critério de redução de falha (95% de sucesso) foi atingido.")
else:
    print("\nFALHA: O critério de redução de falha (95% de sucesso) NÃO foi atingido.")