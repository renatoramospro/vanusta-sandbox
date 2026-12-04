import time
import random

# Configurações do sistema
MAX_CPU_USAGE = 100
CPU_THRESHOLD = 90
CRITICAL_QUEUE_CAPACITY = 10
CRITICAL_QUEUE_THRESHOLD = 80 # 80% de 10 = 8

class LoadSheddingCore:
    def __init__(self):
        self.critical_queue = []
        self.low_priority_queue = []
        self.cpu_usage = 0
        self.critical_success_count = 0
        self.critical_received_count = 0

    def set_cpu_load(self, usage):
        """Simula a leitura do uso de CPU."""
        self.cpu_usage = usage

    def process_message(self, priority: int, message_id: int) -> tuple[bool, str]:
        """Tenta processar uma mensagem, aplicando Load Shedding."""
        self.critical_received_count += 1

        # 1. Checagem de Gatilho de Rejeição (Load Shedding)
        is_overloaded = self.cpu_usage > CPU_THRESHOLD
        is_critical_queue_full = len(self.critical_queue) >= CRITICAL_QUEUE_CAPACITY

        if priority == 2 and (is_overloaded or is_critical_queue_full):
            # Descarte determinístico de baixa prioridade
            return False, "503 Service Unavailable: System Overloaded"

        # 2. Enfileiramento/Processamento
        if priority == 0:
            self.critical_queue.append(message_id)
            # Simula processamento bem-sucedido para P0
            self.critical_success_count += 1
            return True, "200 OK"
        elif priority == 1:
            # Prioridade média, aceita se não houver sobrecarga extrema
            if not is_overloaded:
                self.low_priority_queue.append(message_id)
                return True, "200 OK"
            else:
                return False, "503 Service Unavailable: System Overloaded"
        elif priority == 2:
            # Se não foi descartado acima, enfileira (apenas para simulação de recebimento)
            self.low_priority_queue.append(message_id)
            return True, "200 OK" # Aceita se não houver gatilho

        return False, "Error"

    def get_critical_success_rate(self) -> float:
        if self.critical_received_count == 0:
            return 0.0
        return self.critical_success_count / self.critical_received_count

# --- SIMULAÇÃO DE TESTE ---
core = LoadSheddingCore()
NUM_MESSAGES = 1000

# Cenário de Estresse: CPU em 95%
core.set_cpu_load(95)

print(f"--- Iniciando Simulação com CPU em {core.cpu_usage}% (Threshold: {CPU_THRESHOLD}%) ---")

# Distribuição de mensagens: 50% P0, 30% P1, 20% P2
messages = []
for i in range(NUM_MESSAGES):
    p = 0 if i % 2 == 0 else (1 if i % 3 == 0 else 2)
    messages.append((p, i + 1))

# Processamento
for priority, msg_id in messages:
    success, status = core.process_message(priority, msg_id)
    # print(f"Msg {msg_id} (P{priority}): Success={success}, Status={status}")

# Resultado
success_rate = core.get_critical_success_rate()

print("\n--- Resultados Finais ---")
print(f"Total de Mensagens Críticas (P0) Recebidas: {core.critical_received_count}")
print(f"Total de Mensagens Críticas (P0) Processadas com Sucesso: {core.critical_success_count}")
print(f"Taxa de Sucesso Crítico (P0): {success_rate:.4f}")

# Verificação do Critério de Sucesso (>= 98%)
assert success_rate >= 0.98, "FALHA: A taxa de sucesso crítico ficou abaixo de 98% sob estresse."

print("\n✅ Critério de Sucesso Atingido: Taxa de sucesso crítico >= 98%.")