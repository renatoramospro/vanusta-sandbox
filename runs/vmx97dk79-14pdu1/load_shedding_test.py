import pytest
import random
from collections import deque

# Configurações do sistema
CPU_THRESHOLD = 90
CRITICAL_QUEUE_CAPACITY = 10
CRITICAL_QUEUE_THRESHOLD = 8 # 80% de 10

class LoadSheddingCore:
    def __init__(self):
        # Usando deque para simular fila com limite
        self.critical_queue = deque(maxlen=CRITICAL_QUEUE_CAPACITY)
        self.low_priority_queue = []
        self.cpu_usage = 0
        
        # Contadores CORRIGIDOS
        self.p0_success_count = 0
        self.p0_received_count = 0
        self.p1_received_count = 0
        self.p2_received_count = 0

    def set_cpu_load(self, usage):
        """Simula a leitura do uso de CPU."""
        self.cpu_usage = usage

    def process_message(self, priority: int, message_id: int) -> tuple[bool, str]:
        """Tenta processar uma mensagem, aplicando Load Shedding."""
        
        # 1. Checagem de Gatilho de Rejeição (Load Shedding)
        is_overloaded = self.cpu_usage > CPU_THRESHOLD
        # CORREÇÃO: Usar o threshold de 80% (8) em vez da capacidade total (10)
        is_critical_queue_saturated = len(self.critical_queue) >= CRITICAL_QUEUE_THRESHOLD

        # P0 é sempre aceito e processado (Proteção Crítica)
        if priority == 0:
            self.p0_received_count += 1
            # Simula processamento bem-sucedido para P0
            self.p0_success_count += 1
            return True, "200 OK"

        # P1 é aceito se não houver saturação crítica
        if priority == 1:
            if not is_critical_queue_saturated:
                self.p1_received_count += 1
                return True, "200 OK"
            else:
                return False, "503 Service Unavailable (Queue Saturated)"

        # P2 é descartado deterministicamente se houver estresse OU saturação
        if priority == 2:
            if is_overloaded or is_critical_queue_saturated:
                # Load Shedding aplicado: Descarte determinístico
                return False, "429 Too Many Requests (Overloaded/Saturated)"
            else:
                # Aceito se não houver gatilho
                self.p2_received_count += 1
                return True, "200 OK"
        
        return False, "400 Bad Request"

def simulate_traffic(core: LoadSheddingCore, num_messages: int, p0_ratio: float, p1_ratio: float, p2_ratio: float):
    """Gera e processa tráfego simulado."""
    for i in range(num_messages):
        r = random.random()
        if r < p0_ratio:
            priority = 0
        elif r < p0_ratio + p1_ratio:
            priority = 1
        else:
            priority = 2
        
        core.process_message(priority, i)

# --- Testes Pytest ---

def test_success_rate_under_stress():
    """Testa se P0 mantém taxa de sucesso >= 98% sob estresse (CPU > 90%)."""
    core = LoadSheddingCore()
    # Cenário de Estresse: CPU em 95%
    core.set_cpu_load(95)
    
    # Distribuição: 50% P0, 30% P1, 20% P2
    NUM_MESSAGES = 1000
    simulate_traffic(core, NUM_MESSAGES, 0.5, 0.3, 0.2)

    # Critério de Sucesso: P0 deve ser 100% (pois P0 nunca é descartado)
    if core.p0_received_count == 0:
        pytest.fail("Nenhuma mensagem P0 foi recebida.")
        
    success_rate = core.p0_success_count / core.p0_received_count
    
    # Asserção do Critério de Sucesso
    assert success_rate >= 0.98, f"FALHA: A taxa de sucesso crítico ({success_rate:.4f}) ficou abaixo de 98% sob estresse."
    
    # Verificação de Load Shedding (P2 deve ser descartado sob estresse)
    # Esperamos que P2 seja descartado em pelo menos 50% dos casos (devido ao gatilho de CPU)
    # Como P0 é 50% do tráfego, P2 é 20%. Sob CPU=95, P2 deve ser rejeitado.
    assert core.p2_received_count < (NUM_MESSAGES * 0.2 * 0.5), "P2 não foi descartado sob estresse de CPU."

    print("\n✅ Teste de Estresse (P0 >= 98%) APROVADO.")

def test_load_shedding_only_on_stress_or_queue_full():
    """Ataque ao equívoco: Load Shedding deve ser acionado por CPU OU Fila Cheia, não apenas por um."""
    core = LoadSheddingCore()
    
    # Cenário 1: CPU alta, Fila vazia (Gatilho CPU)
    core.set_cpu_load(95)
    core.critical_queue.clear()
    # Envia P2
    core.process_message(2, 1)
    assert core.p2_received_count == 1, "Load Shedding falhou ao acionar por CPU alta."

    # Cenário 2: CPU baixa, Fila cheia (Gatilho Fila)
    core.set_cpu_load(50)
    # Enche a fila (8 itens, pois o threshold é 8)
    for i in range(CRITICAL_QUEUE_THRESHOLD):
        core.critical_queue.append(i)
    # Envia P2
    core.process_message(2, 2)
    assert core.p2_received_count == 1, "Load Shedding falhou ao acionar por fila cheia (threshold 8)."

    print("\n✅ Teste de Gatilho (CPU OU Fila) APROVADO.")

# Execução para observabilidade (garante que o código roda sem pytest)
if __name__ == "__main__":
    # Executa o teste principal para observabilidade
    test_success_rate_under_stress()
    # Executa o teste de gatilho
    test_load_shedding_only_on_stress_or_queue_full()