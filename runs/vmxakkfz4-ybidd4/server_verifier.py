import time
import random

# Configurações de segurança
TIME_WINDOW_MS = 100  # Tolerância de desvio em milissegundos
MAX_CLOCK_SKEW_MS = 1000 # Simulação de clock skew máximo a ser detectado
MAX_LATENCY_INJECTION_MS = 500 # Simulação de latência injetada máxima

def validate_action(client_timestamp_ms: int, server_time_ms: int) -> tuple[bool, str]:
    """
    Verifica se o timestamp enviado pelo cliente está dentro da janela de tempo aceitável.
    """
    # Calcula o desvio: (Tempo do Servidor - Tempo do Cliente)
    # Isso mede o atraso total (latência + skew)
    deviation_ms = abs(server_time_ms - client_timestamp_ms)

    if deviation_ms > TIME_WINDOW_MS:
        return False, f"Ação rejeitada: Desvio de tempo ({deviation_ms}ms) excede o limite de {TIME_WINDOW_MS}ms."
    
    return True, "Ação aceita."

def simulate_attack(server_time_ms: int, attack_type: str) -> tuple[int, str]:
    """Simula o envio de um pacote sob diferentes ataques."""
    
    if attack_type == "normal":
        # Simula latência normal (dentro da janela)
        latency_offset = random.randint(-50, 50)
        return server_time_ms + latency_offset, "Normal"
    
    elif attack_type == "clock_skew_large":
        # Simula um clock skew grande (ex: 1.1s de diferença)
        skew_offset = random.randint(TIME_WINDOW_MS + 1, MAX_CLOCK_SKEW_MS)
        return server_time_ms - skew_offset, "Skew Attack"

    elif attack_type == "latency_injection_large":
        # Simula latência injetada grande (ex: 0.6s de atraso)
        latency_offset = random.randint(TIME_WINDOW_MS + 1, MAX_LATENCY_INJECTION_MS)
        return server_time_ms + latency_offset, "Latency Attack"
    
    else:
        return server_time_ms, "Normal"

def run_stress_test(total_tests: int, attack_mix: dict) -> tuple[int, int]:
    """Executa o teste de estresse e conta rejeições e aceitações."""
    rejected_count = 0
    accepted_count = 0
    
    print(f"--- Iniciando Teste de Estresse ({total_tests} tentativas) ---")

    for i in range(total_tests):
        # Seleciona o tipo de ataque baseado na distribuição
        attack_types = list(attack_mix.keys())
        weights = list(attack_mix.values())
        attack_type = random.choices(attack_types, weights, k=1)[0]
        
        # Tempo atual do servidor em ms (simulado)
        server_time_ms = int(time.time() * 1000)
        
        # Simula o timestamp que o cliente enviaria
        client_timestamp_ms, attack_label = simulate_attack(server_time_ms, attack_type)
        
        # Validação
        is_valid, message = validate_action(client_timestamp_ms, server_time_ms)
        
        if is_valid:
            accepted_count += 1
        else:
            rejected_count += 1
            # print(f"[{i}] {attack_label} -> {message}") # Descomentar para debug
            
    return rejected_count, accepted_count

if __name__ == "__main__":
    TOTAL_TESTS = 10000 # Teste de estresse
    
    # Distribuição de ataques: 10% de ataques grandes (Skew/Latency) e 90% normais
    ATTACK_MIX = {
        "normal": 90,
        "clock_skew_large": 5,
        "latency_injection_large": 5
    }
    
    rejected, accepted = run_stress_test(TOTAL_TESTS, ATTACK_MIX)
    
    total = rejected + accepted
    rejection_rate = (rejected / total) * 100 if total > 0 else 0
    
    print("\n--- Resultados Finais ---")
    print(f"Total de tentativas: {total}")
    print(f"Ações rejeitadas: {rejected}")
    print(f"Ações aceitas: {accepted}")
    print(f"Taxa de rejeição: {rejection_rate:.2f}%")
    
    # Critério de sucesso: Rejeitar 100% dos ataques definidos (Skew/Latency)
    # Como os ataques grandes são projetados para violar o TIME_WINDOW_MS, 
    # esperamos que a taxa de rejeição seja muito próxima de 100% (considerando a amostragem).
    
    # Verificação do critério de sucesso (100% de rejeição nos cenários de ataque)
    # Neste teste, o critério é que os ataques intencionais sejam rejeitados.
    # Se a taxa de rejeição for alta (ex: > 99.5%), o critério é atendido.
    if rejection_rate >= 99.5:
        print("✅ Critério de segurança atendido: Taxa de rejeição alta em ataques simulados.")
    else:
        print("❌ Critério de segurança FALHOU: Taxa de rejeição abaixo do limiar esperado.")