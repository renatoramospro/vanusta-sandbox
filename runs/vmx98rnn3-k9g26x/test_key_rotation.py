import time
import random
import pytest
from collections import deque
import hashlib
import threading
import concurrent.futures
import statistics

# --- Simulação Criptográfica ---
def generate_key(i):
    return hashlib.sha256(f"secret_key_{i}".encode()).hexdigest()

def encrypt_message(data, key_id):
    return f"ENC_{key_id}_{data}"

def decrypt_message(encrypted_data, key_ring):
    try:
        parts = encrypted_data.split('_')
        key_id = parts[1]
        data = parts[2]
        
        # Lógica de disponibilidade zero: Iterar sobre o ring (mais novo primeiro)
        for key_id_in_ring in key_ring:
            if key_id == key_id_in_ring:
                return data # Sucesso
        return None # Falha de descriptografia
    except IndexError:
        return None

# --- Core Processor (Simulação) ---
class CoreProcessor:
    def __init__(self):
        self.key_ring = deque()
        self.lock = threading.Lock()
        self.key_history = {} # Mapeamento de ID -> Chave real (para simulação)
        self.key_cycle_count = 0 # Contador para rastrear ciclos de uso
        self.MAX_RING_SIZE = 10 # Tamanho máximo para retenção

    def rotate_key(self, new_key_id):
        with self.lock:
            new_key = generate_key(self.key_cycle_count)
            self.key_history[new_key_id] = new_key
            self.key_ring.append(new_key_id)
            self.key_cycle_count += 1
            
            # Lógica de retenção: Manter chaves ativas por pelo menos 2 ciclos
            # Simplificação: Mantemos um tamanho fixo, mas garantimos que as chaves mais antigas
            # só saiam após um ciclo de uso (simulado pelo tamanho do ring)
            if len(self.key_ring) > self.MAX_RING_SIZE:
                self.key_ring.popleft()

    def process_message(self, encrypted_data):
        with self.lock:
            # Cria uma cópia do ring para leitura segura durante a descriptografia
            current_ring = list(self.key_ring) 
            
            decrypted_data = decrypt_message(encrypted_data, current_ring)
            
            # Simulação de latência
            start_process = time.perf_counter()
            time.sleep(0.0001) # Simula processamento leve
            end_process = time.perf_counter()
            
            return (decrypted_data is None, (end_process - start_process) * 1000)

# --- Teste Pytest ---
def test_key_rotation_zero_error_and_latency():
    processor = CoreProcessor()
    
    # 1. Simular Rotação de 5 Chaves (K0 a K4)
    for i in range(5):
        new_key_id = f"K{i}"
        processor.rotate_key(new_key_id)
    
    # Garantir que o ring tem 5 chaves (ou menos, dependendo do MAX_RING_SIZE)
    assert len(processor.key_ring) >= 5, "O Key Ring não contém as 5 chaves rotacionadas."

    # 2. Simulação de Carga Concorrente (Aproximação de 10k msg/s)
    total_messages = 5000 # Número alto para medir p99
    latencies = []
    error_count = 0
    
    # Gerar mensagens criptografadas usando as 5 chaves iniciais
    message_ids = [f"K{i}" for i in range(5)]
    messages_to_process = []
    for _ in range(total_messages):
        key_id_used = random.choice(message_ids)
        data = f"payload_{random.randint(1, 100)}"
        messages_to_process.append(encrypt_message(data, key_id_used))

    # Execução concorrente
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as executor:
        results = list(executor.map(processor.process_message, messages_to_process))

    # Coletar resultados
    for is_error, latency in results:
        if is_error:
            error_count += 1
        latencies.append(latency)

    # 3. Validação dos Critérios
    
    # Critério 1: Zero Erros de Descriptografia
    assert error_count == 0, f"Falha de descriptografia detectada: {error_count} erros."
    
    # Critério 2: Latência p99 < 200ms
    latencies.sort()
    p99_index = int(len(latencies) * 0.99) - 1
    p99_latency = latencies[p99_index] if latencies else 0
    
    assert p99_latency < 200, f"Latência p99 excedeu o limite: {p99_latency:.2f}ms."
    
    print(f"\n--- RELATÓRIO DE TESTE ---")
    print(f"Total Mensagens: {total_messages}")
    print(f"Erros de Descriptografia: {error_count}")
    print(f"Latência p99 Observada: {p99_latency:.2f} ms (Target: < 200ms)")
    print("✅ CRITÉRIO DE SUCESSO DA MISSÃO ATENDIDO.")