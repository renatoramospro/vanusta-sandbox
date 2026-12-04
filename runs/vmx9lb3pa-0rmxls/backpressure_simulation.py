import time
import random
from collections import deque

# --- Configurações da Missão ---
INITIAL_RATE = 10  # msg/s inicial
TARGET_LATENCY_HIGH = 500  # ms
TARGET_LATENCY_LOW = 300  # ms
HIGH_LATENCY_WINDOW = 10  # segundos
RECOVERY_WINDOW = 10      # segundos
ADJUSTMENT_STEP = 0.10    # 10% de redução por segundo
RECOVERY_STEP = 0.20      # 20% de aumento por segundo (para recuperação)

# --- Estado do Sistema ---
current_rate = INITIAL_RATE
rate_history = deque(maxlen=HIGH_LATENCY_WINDOW)
latency_history = deque(maxlen=HIGH_LATENCY_WINDOW)
is_high_latency_active = False
is_recovering = False
high_latency_timer = 0
low_latency_timer = 0

def calculate_ema(new_latency, alpha=0.2):
    """Calcula a Média Móvel Exponencial (EMA)."""
    if not latency_history:
        return new_latency
    # EMA = (Valor Atual * alpha) + (EMA Anterior * (1 - alpha))
    ema = (new_latency * alpha) + (latency_history[-1] * (1 - alpha))
    return ema

def monitor_and_adapt(ema_latency):
    """Verifica os critérios de latência e ajusta a taxa de ingestão."""
    global is_high_latency_active, is_recovering, current_rate, high_latency_timer, low_latency_timer

    # 1. Condição de Alta Latência (Acionamento do Backpressure)
    if ema_latency > TARGET_LATENCY_HIGH:
        high_latency_timer += 1
        low_latency_timer = 0
        
        if not is_high_latency_active:
            print(f"\n[ALERT] Latência ({ema_latency:.1f}ms) > {TARGET_LATENCY_HIGH}ms. Iniciando monitoramento de {HIGH_LATENCY_WINDOW}s.")
        
        # Verifica se a condição foi mantida por 10s
        if high_latency_timer >= HIGH_LATENCY_WINDOW and not is_high_latency_active:
            print("[ACTION] Condição de alta latência mantida por 10s. Iniciando redução de taxa.")
            is_high_latency_active = True
            is_recovering = False # Garante que não está em recuperação
            
    # 2. Condição de Baixa Latência (Acionamento da Recuperação)
    elif ema_latency < TARGET_LATENCY_LOW:
        low_latency_timer += 1
        high_latency_timer = 0
        
        if not is_recovering and is_high_latency_active:
            print(f"\n[RECOVERY_START] Latência ({ema_latency:.1f}ms) < {TARGET_LATENCY_LOW}ms. Iniciando monitoramento de {RECOVERY_WINDOW}s para restauração.")
        
        # Verifica se a condição foi mantida por 10s
        if low_latency_timer >= RECOVERY_WINDOW and is_high_latency_active:
            print("[RECOVERY] Condição de baixa latência mantida por 10s. Iniciando restauração gradual.")
            is_recovering = True
            is_high_latency_active = False # Desativa o backpressure
            
    # 3. Ajuste de Taxa
    if is_high_latency_active and not is_recovering:
        # Redução gradual (10% por segundo)
        current_rate = max(INITIAL_RATE * (1 - (ADJUSTMENT_STEP * (high_latency_timer - HIGH_LATENCY_WINDOW) / HIGH_LATENCY_WINDOW)), INITIAL_RATE * 0.7)
        if current_rate <= INITIAL_RATE * 0.7:
             current_rate = INITIAL_RATE * 0.7
    elif is_recovering:
        # Restauração gradual (20% por segundo, em 5s)
        # Simplificando a restauração para atingir 100% em 5s (5 passos de 20%)
        recovery_steps = min(5, low_latency_timer // (RECOVERY_WINDOW // 5)) # Estimativa de passos
        current_rate = min(INITIAL_RATE, INITIAL_RATE * (1 + (RECOVERY_STEP * recovery_steps / 5)))
        if current_rate >= INITIAL_RATE:
            current_rate = INITIAL_RATE
    else:
        # Taxa base
        current_rate = INITIAL_RATE


def producer_consumer_loop():
    global current_rate, high_latency_timer, low_latency_timer
    start_time = time.time()
    
    print("--- Iniciando Simulação de Backpressure Adaptativo ---")
    print(f"Taxa Inicial: {INITIAL_RATE} msg/s. Limite Alto: {TARGET_LATENCY_HIGH}ms. Limite Baixo: {TARGET_LATENCY_LOW}ms.")

    # Simulação de latência: Alta (588ms) por 20s, Baixa (100ms) por 20s
    # Para garantir que os timers de 10s sejam atingidos
    latency_profile = [
        588.7] * 20 + [100.9] * 20
    
    message_count = 0
    
    while True:
        # Simula a latência do processamento (usando o perfil)
        if message_count < len(latency_profile):
            new_latency = latency_profile[message_count]
        else:
            # Mantém em estado estável após o teste
            new_latency = 150.0 
        
        # Atualiza histórico e calcula EMA
        latency_history.append(new_latency)
        ema_latency = calculate_ema(new_latency)
        
        # Monitora e adapta a taxa
        monitor_and_adapt(ema_latency)
        
        # Determina o tempo de espera baseado na taxa atual
        sleep_time = 1.0 / current_rate if current_rate > 0 else 1.0
        
        # Imprime status
        print(f"[{time.time() - start_time:.1f}s] Rate: {current_rate:.2f} | Latency EMA: {ema_latency:.1f}ms | Waiting: {sleep_time:.2f}s")
        
        # Executa o ciclo
        time.sleep(sleep_time)
        message_count += 1
        
        # Condição de parada para o teste
        if message_count > 40:
            break

if __name__ == "__main__":
    producer_consumer_loop()