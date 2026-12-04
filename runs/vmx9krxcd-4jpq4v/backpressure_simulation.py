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

def calculate_ema(new_latency, alpha=0.2):
    """Calcula a Média Móvel Exponencial (EMA)."""
    if not latency_history:
        return new_latency
    # EMA = (Valor Atual * alpha) + (EMA Anterior * (1 - alpha))
    ema = (new_latency * alpha) + (latency_history[-1] * (1 - alpha))
    return ema

def monitor_and_adapt(ema_latency):
    """Verifica os critérios de latência e ajusta a taxa de ingestão."""
    global is_high_latency_active, is_recovering, current_rate

    # 1. Condição de Alta Latência (Acionamento do Backpressure)
    if ema_latency > TARGET_LATENCY_HIGH:
        if not is_high_latency_active:
            print(f"\n[ALERT] Latência ({ema_latency:.1f}ms) > {TARGET_LATENCY_HIGH}ms. Iniciando monitoramento de {HIGH_LATENCY_WINDOW}s.")
        
        # Verifica se a condição foi mantida por 10s
        if len(latency_history) == HIGH_LATENCY_WINDOW and all(l > TARGET_LATENCY_HIGH for l in latency_history):
            if not is_high_latency_active:
                print("[ACTION] Condição de alta latência mantida por 10s. Iniciando redução de taxa.")
                is_high_latency_active = True
                is_recovering = False # Garante que não está em recuperação
                
                # Inicia a redução gradual
                while current_rate > INITIAL_RATE * 0.7:
                    current_rate = max(INITIAL_RATE * 0.7, current_rate * (1 - ADJUSTMENT_STEP))
                    print(f"[BACKPRESSURE] Taxa reduzida para: {current_rate:.2f} msg/s.")
                    time.sleep(1) # Ajuste a cada 1s conforme critério
        
    # 2. Condição de Baixa Latência (Recuperação)
    elif ema_latency < TARGET_LATENCY_LOW:
        if is_high_latency_active and not is_recovering:
            print(f"\n[INFO] Latência ({ema_latency:.1f}ms) < {TARGET_LATENCY_LOW}ms. Iniciando monitoramento de recuperação por {RECOVERY_WINDOW}s.")
            is_recovering = True
            is_high_latency_active = False # Desativa o estado de alta latência
            
            # Verifica se a condição de baixa latência foi mantida por 10s
            if len(latency_history) == RECOVERY_WINDOW and all(l < TARGET_LATENCY_LOW for l in latency_history):
                print("[RECOVERY] Condição de baixa latência mantida por 10s. Iniciando restauração gradual.")
                
                # Restaura gradualmente em 5s (ajuste a cada 1s para simular o tempo)
                while current_rate < INITIAL_RATE:
                    current_rate = min(INITIAL_RATE, current_rate * (1 + RECOVERY_STEP))
                    print(f"[RECOVERY] Taxa restaurada para: {current_rate:.2f} msg/s.")
                    time.sleep(1) # Restaura a cada 1s
                print("[SUCCESS] Taxa restaurada ao 100%.")

def producer_consumer_loop():
    """Simula o fluxo de processamento."""
    global current_rate
    
    print(f"--- Iniciando Simulação de Backpressure Adaptativo ---")
    print(f"Taxa Inicial: {INITIAL_RATE} msg/s. Limite Alto: {TARGET_LATENCY_HIGH}ms. Limite Baixo: {TARGET_LATENCY_LOW}ms.")
    
    start_time = time.time()
    
    # Simulação de 40 segundos para cobrir ciclos de 10s
    while time.time() - start_time < 40:
        
        # 1. Simulação de Processamento (Consumidor)
        # Simula latência alta nos primeiros 20s, depois baixa
        if time.time() - start_time < 20:
            # Latência alta (acima de 500ms)
            processing_latency = random.uniform(550, 700) 
        else:
            # Latência baixa (abaixo de 300ms)
            processing_latency = random.uniform(100, 250)
            
        # Atualiza histórico de latência
        latency_history.append(processing_latency)
        
        # 2. Cálculo de Métricas
        ema_latency = calculate_ema(processing_latency)
        
        # 3. Monitoramento e Adaptação (Executado a cada ciclo)
        monitor_and_adapt(ema_latency)
        
        # 4. Produção (Produtor)
        # Determina o tempo de espera baseado na taxa atual (1/rate)
        sleep_time = 1.0 / current_rate
        
        # Simula a ingestão de uma mensagem
        print(f"[{time.time() - start_time:.1f}s] Rate: {current_rate:.2f} | Latency EMA: {ema_latency:.1f}ms | Waiting: {sleep_time:.2f}s")
        
        time.sleep(sleep_time)

if __name__ == "__main__":
    producer_consumer_loop()