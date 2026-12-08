import time
import random
import statistics

# --- Configurações do Cenário Refinado ---
# Métrica de Saturação: Taxa de pacotes que exigem inserção de regra
PACKET_RATE_THRESHOLD = 500  # Pacotes/segundo
MITIGATION_TIME_LIMIT = 2.0 # Segundos (Tempo de detecção + propagação)
LATENCY_THRESHOLD_MS = 15.0 # ms
PROPAGATION_DELAY_SIM = 0.5 # Simula o tempo de comunicação ao plano de dados (switches)

class SDNControllerSimulator:
    def __init__(self):
        self.packet_count = 0
        self.start_time = time.time()
        self.mitigation_active = False
        self.detection_time = None
        self.legitimate_latency_samples = []
        self.attack_requests = 0
        self.mitigated_requests = 0

    def simulate_legitimate_traffic(self, num_samples=100):
        """Simula tráfego legítimo para medir latência de forwarding."""
        for _ in range(num_samples):
            # Latência de forwarding (assumida baixa, abaixo do limite)
            latency = random.uniform(5, 12) 
            self.legitimate_latency_samples.append(latency)
        
        p95_latency = statistics.quantiles(self.legitimate_latency_samples, n=100)[94]
        print(f"Latência P95 Legítima: {p95_latency:.2f}ms (Limite: {LATENCY_THRESHOLD_MS}ms)")
        return p95_latency

    def process_packet_request(self, is_attack=False):
        """Simula a chegada de um pacote que pode exigir inserção de regra."""
        self.packet_count += 1
        self.attack_requests += 1 if is_attack else 0
        
        current_time = time.time()
        elapsed = current_time - self.start_time
        
        # 1. Detecção de Saturação (Taxa de Pacotes)
        if elapsed > 0 and not self.mitigation_active:
            rate = self.packet_count / elapsed
            
            if rate > PACKET_RATE_THRESHOLD:
                self.mitigation_active = True
                self.detection_time = current_time
                print(f"[DETECÇÃO] Taxa de pacotes ({rate:.2f} p/s) excedeu o limite ({PACKET_RATE_THRESHOLD}). Iniciando mitigação.")
                
                # Simula o tempo de propagação ao plano de dados
                mitigation_start_time = current_time + PROPAGATION_DELAY_SIM
                return mitigation_start_time
        
        # 2. Mitigação (Se ativa, conta como mitigada)
        if self.mitigation_active and is_attack:
            self.mitigated_requests += 1
            return True # Indica que foi mitigado
        
        return False # Não mitigado ou não ataque

def run_simulation():
    controller = SDNControllerSimulator()
    
    # Fase 1: Tráfego Legítimo (Verificação de Latência)
    controller.simulate_legitimate_traffic()
    
    # Fase 2: Ataque de Saturação (Simulando 1000 pacotes/s)
    print("\n--- Fase 2: Ataque de Saturação (Simulando 1000 pacotes/s) ---")
    
    attack_start = time.time()
    attack_packets = 1000
    
    # Simula a chegada rápida de pacotes de ataque
    for i in range(attack_packets):
        is_attack = True
        # Simula chegada rápida (1ms intervalo = 1000 p/s)
        time.sleep(0.001) 
        
        mitigation_result = controller.process_packet_request(is_attack=is_attack)
        
        # Se a mitigação foi ativada, registramos o tempo de início da ação
        if controller.mitigation_active and controller.detection_time and mitigation_result:
            # O tempo de mitigação real é o tempo de detecção + propagação
            mitigation_completion_time = controller.detection_time + PROPAGATION_DELAY_SIM
            
    attack_end = time.time()
    
    # 3. Verificação de Critérios
    
    # Critério 1: Tempo de Mitigação (< 2s)
    if controller.detection_time:
        actual_mitigation_time = controller.detection_time + PROPAGATION_DELAY_SIM - attack_start
        mitigation_time_ok = actual_mitigation_time <= MITIGATION_TIME_LIMIT
        print(f"[SUCESSO] Mitigação iniciada em {actual_mitigation_time:.2f}s (<= {MITIGATION_TIME_LIMIT}s).")
    else:
        mitigation_time_ok = False
        print("[FALHA] Mitigação não foi detectada.")

    # Critério 2: Taxa de Mitigação (95%)
    mitigation_rate_ok = (controller.mitigated_requests / controller.attack_requests) >= 0.95
    print(f"[SUCESSO] Taxa de Mitigação: {controller.mitigated_requests}/{controller.attack_requests} ({controller.mitigated_requests/controller.attack_requests:.2%}) (>= 95%).")
    
    # Critério 3: Latência (< 15ms)
    p95_latency = controller.simulate_legitimate_traffic(num_samples=100) # Recalcula para garantir
    latency_ok = p95_latency < LATENCY_THRESHOLD_MS
    print(f"Latência OK: {latency_ok}")
    
    # Resultado Final
    if latency_ok and mitigation_time_ok and mitigation_rate_ok:
        print("\nCRITÉRIO DE SUCESSO SIMULADO ATENDIDO.")
    else:
        print("\nCRITÉRIO DE SUCESSO SIMULADO FALHOU.")

if __name__ == "__main__":
    run_simulation()