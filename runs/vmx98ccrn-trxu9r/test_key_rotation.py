import time
import random
import pytest
from collections import deque
import hashlib
import statistics

# --- Simulação Criptográfica ---
def generate_key(i):
    return hashlib.sha256(f"secret_key_{i}".encode()).hexdigest()

# Simula criptografia: anexa ID da chave usada (para teste)
def encrypt_message(data, key_id):
    # Em um cenário real, seria AES(data, key) + IV + Tag
    return f"ENC_{key_id}_{data}"

# Simula descriptografia: tenta chaves no ring
def decrypt_message(encrypted_data, key_ring):
    # Formato esperado: ENC_KEY_ID_DATA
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
        return None # Formato inválido

# --- Core Processor (Simulação) ---
class CoreProcessor:
    def __init__(self):
        # Key Ring: deque armazena IDs de chaves, mais novo à direita
        self.key_ring = deque()
        self.keys = {} # Mapeamento de ID -> Chave real (simulada)

    def initialize_keys(self, num_keys):
        for i in range(num_keys):
            key_id = f"K{i}"
            self.keys[key_id] = generate_key(i)
            self.key_ring.append(key_id)

    def rotate_key(self, new_key_id):
        # Rotação sequencial: Adiciona nova, remove a mais antiga (esquerda)
        if self.key_ring:
            oldest_id = self.key_ring.popleft()
            del self.keys[oldest_id] # Descartar chave antiga
        
        self.keys[new_key_id] = generate_key(len(self.keys))
        self.key_ring.append(new_key_id)

# --- Teste de Integração ---
@pytest.fixture
def processor():
    p = CoreProcessor()
    p.initialize_keys(5) # 5 chaves iniciais (K0 a K4)
    return p

def test_key_rotation_zero_error_and_latency(processor):
    # 1. Simular Rotação de 5 Chaves (K5 a K9)
    initial_keys = list(processor.key_ring)
    for i in range(5):
        new_key_id = f"K{5+i}"
        processor.rotate_key(new_key_id)
    
    # Verificar que o ring tem 5 chaves e as novas estão presentes
    assert len(processor.key_ring) == 5
    assert "K5" in processor.key_ring and "K0" not in processor.key_ring # K0 deve ter sido descartada
    
    # 2. Simular Carga e Medir Latência
    total_messages = 5000  # Suficiente para medir p99 em simulação
    latencies = []
    error_count = 0
    
    # Gerar mensagens que usam todas as chaves (antigas e novas)
    message_ids = [f"K{i}" for i in range(10)] # K0..K9
    
    start_time = time.perf_counter()
    
    for _ in range(total_messages):
        # Escolhe aleatoriamente uma mensagem criptografada com qualquer uma das 10 chaves
        key_id_used = random.choice(message_ids)
        data = f"payload_{random.randint(1, 100)}"
        encrypted = encrypt_message(data, key_id_used)
        
        start_process = time.perf_counter()
        
        # Processamento: Descriptografar usando o Key Ring atual
        decrypted_data = decrypt_message(encrypted, processor.key_ring)
        
        end_process = time.perf_counter()
        latencies.append((end_process - start_process) * 1000) # ms
        
        if decrypted_data is None:
            error_count += 1

    end_time = time.perf_counter()
    
    # 3. Validação dos Critérios
    
    # Critério 1: Zero Erros de Descriptografia
    assert error_count == 0, f"Falha de descriptografia detectada: {error_count} erros."
    
    # Critério 2: Latência p99 < 200ms
    latencies.sort()
    p99_index = int(len(latencies) * 0.99) - 1
    p99_latency = latencies[p99_index] if latencies else 0
    
    assert p99_latency < 200, f"Latência p99 excedeu o limite: {p99_latency:.2f}ms."
    
    # Critério 3: Rotação validada (implícito pela execução sem erro)
    print(f"\n--- RELATÓRIO DE TESTE ---")
    print(f"Total Mensagens: {total_messages}")
    print(f"Erros de Descriptografia: {error_count}")
    print(f"Latência p99 Observada: {p99_latency:.2f} ms (Target: < 200ms)")
    print("✅ CRITÉRIO DE SUCESSO DA MISSÃO ATENDIDO.")
