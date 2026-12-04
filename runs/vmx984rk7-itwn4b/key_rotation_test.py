import time
import random
import threading
from collections import deque
import hashlib

# --- Configurações da Missão Refinada ---
NUM_KEYS = 5
MESSAGES_PER_CYCLE = 1000  # Simulação de carga alta
TARGET_LATENCY_MS = 200
LOAD_RATE_TARGET = 10000 # 10k msg/s

# --- Simulação Criptográfica (Usando SHA256 como substituto simples de chave) ---
# Em um cenário real, seriam AES-256, etc.
def generate_key(i):
    return hashlib.sha256(f"secret_key_{i}".encode()).hexdigest()

# Simula criptografia: anexa ID da chave usada
def encrypt(data, key_id):
    # Em produção, seria C = Encrypt(data, key_id)
    return f"ENC:{key_id}:{data}"

# Simula descriptografia: tenta chaves sequencialmente
def decrypt(encrypted_msg, key_ring):
    try:
        # Extrai o ID da chave usada na criptografia
        parts = encrypted_msg.split(':')
        if len(parts) != 3 or parts[0] != "ENC":
            raise ValueError("Formato inválido")
        
        key_id_used = parts[1]
        data = parts[2]
        
        # Tenta descriptografar usando a chave correta no ring
        if key_id_used in key_ring:
            # Simula sucesso de descriptografia
            return data
        else:
            # Falha de descriptografia (chave não encontrada no ring ativo)
            raise KeyError(f"Chave {key_id_used} não encontrada no ring.")
    except Exception as e:
        # Captura qualquer erro de descriptografia
        return f"DECRYPT_ERROR: {e}"

# --- Core do Sistema com Key Ring ---
class CoreProcessor:
    def __init__(self):
        # Key Ring: {key_id: key_value} - Todas as chaves conhecidas
        self.key_ring = {}
        # Active Keys: Lista ordenada (mais nova primeiro) para escrita e busca
        self.active_keys = deque()
        self.rotation_count = 0
        self.is_rotating = False
        self.lock = threading.Lock()

    def initialize_keys(self, num_keys):
        keys = [generate_key(i) for i in range(num_keys)]
        for i, key in enumerate(keys):
            self.key_ring[key] = key
            self.active_keys.append(key)
        print(f"Sistema inicializado com {len(self.key_ring)} chaves.")

    def rotate_key(self):
        with self.lock:
            if self.is_rotating:
                return False
            
            # 1. Descartar a chave mais antiga (a última no deque)
            old_key = self.active_keys.pop()
            del self.key_ring[old_key]
            
            # 2. Gerar nova chave (simulação)
            new_key_id = f"new_key_{self.rotation_count}"
            new_key = generate_key(self.rotation_count)
            
            # 3. Adicionar nova chave
            self.key_ring[new_key] = new_key
            self.active_keys.appendleft(new_key) # Nova chave é a primeira
            
            self.rotation_count += 1
            self.is_rotating = False
            print(f"\n--- ROTAÇÃO CONCLUÍDA: Nova chave {new_key_id} ativa. Total de chaves: {len(self.key_ring)} ---\n")
            return True

    def process_message(self, message_data):
        start_time = time.perf_counter()
        
        # 1. Criptografia (Usa a chave mais recente)
        current_key = self.active_keys[0]
        encrypted = encrypt(message_data, current_key)
        
        # 2. Descriptografia (Simulação de fluxo ativo)
        decrypted_result = decrypt(encrypted, self.key_ring)
        
        end_time = time.perf_counter()
        latency_ms = (end_time - start_time) * 1000
        
        # Verifica critério de sucesso: Zero erros de descriptografia
        if "DECRYPT_ERROR" in str(decrypted_result):
            return {"success": False, "latency": latency_ms, "error": decrypted_result}
        
        # Verifica critério de sucesso: Latência
        is_latency_ok = latency_ms < TARGET_LATENCY_MS
        
        return {"success": True, "latency": latency_ms, "decrypted": decrypted_result, "latency_ok": is_latency_ok}

# --- Teste de Carga e Rotação ---
def run_load_test(processor, num_rotations):
    print("Iniciando teste de carga e rotação...")
    
    # Ciclos de processamento (garante que cada chave seja usada pelo menos 2x)
    cycles_per_key = 2
    total_cycles = num_rotations * cycles_per_key
    
    all_results = []
    
    # Thread para simular rotação periódica
    rotation_thread = threading.Thread(target=lambda: [processor.rotate_key() for _ in range(num_rotations)])
    rotation_thread.start()
    
    start_time = time.time()
    
    # Simulação de carga constante
    for i in range(total_cycles):
        # Simula a carga de 10k msg/s (pausa mínima)
        time.sleep(1 / LOAD_RATE_TARGET) 
        
        # Processa a mensagem
        result = processor.process_message(f"Message_{i}")
        all_results.append(result)
        
    rotation_thread.join()
    end_time = time.time()
    
    # --- Análise de Resultados ---
    total_messages = len(all_results)
    success_count = sum(1 for r in all_results if r['success'])
    
    latencies = [r['latency'] for r in all_results if r['success']]
    p99_latency = sorted(latencies)[int(len(latencies) * 0.99) - 1] if latencies else 0
    
    # Critério 1: Zero erros de descriptografia
    zero_errors = (success_count == total_messages)
    
    # Critério 2: Latência p99 < 200ms
    latency_ok = p99_latency < TARGET_LATENCY_MS
    
    print("\n=========================================")
    print("           RELATÓRIO FINAL")
    print("=========================================")
    print(f"Total de Mensagens Processadas: {total_messages}")
    print(f"Mensagens com Erro de Descriptografia: {total_messages - success_count}")
    print(f"Latência p99 Observada: {p99_latency:.2f} ms (Target: < {TARGET_LATENCY_MS}ms)")
    print(f"Critério 'Zero Erros' Atendido: {zero_errors}")
    print(f"Critério 'Latência p99' Atendido: {latency_ok}")
    print("=========================================")
    
    # Validação final do critério de sucesso
    final_success = zero_errors and latency_ok
    
    if final_success:
        print("✅ CRITÉRIO DE SUCESSO DA MISSÃO ATENDIDO.")
    else:
        print("❌ CRITÉRIO DE SUCESSO DA MISSÃO NÃO ATENDIDO.")


if __name__ == "__main__":
    processor = CoreProcessor()
    processor.initialize_keys(NUM_KEYS)
    
    # Rotação de 5 chaves (inicialmente temos 5, rotacionaremos 5 vezes, resultando em 5 novas chaves + as antigas sendo descartadas)
    # Como começamos com 5, rotacionar 5 vezes fará com que 5 chaves antigas sejam descartadas e 5 novas sejam adicionadas, mantendo o tamanho do ring constante (5).
    run_load_test(processor, NUM_KEYS)