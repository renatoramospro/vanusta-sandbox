import time
import threading
from collections import defaultdict, deque
import math

# --- SIMULAÇÃO ATÔMICA DE REDIS PARA GARANTIR EXECUTABILIDADE ---
class MockRedis:
    def __init__(self):
        # Armazena timestamps das requisições: {ip: deque([t1, t2, ...])}
        self.store = defaultdict(lambda: deque(maxlen=5)) 
        self.lock = threading.Lock()

    def get_timestamps(self, ip):
        with self.lock:
            return list(self.store[ip])

    def add_timestamp(self, ip, timestamp):
        with self.lock:
            self.store[ip].append(timestamp)

# --- LÓGICA DE RATE LIMITING (JANELA DESLIZANTE) ---
RATE_LIMIT = 5  # 5 requisições
TIME_WINDOW = 1.0 # Por 1 segundo

def check_rate_limit(ip, redis_mock):
    current_time = time.time()
    timestamps = redis_mock.get_timestamps(ip)
    
    # Remove timestamps fora da janela de tempo (janela deslizante)
    # Mantém apenas timestamps >= (current_time - TIME_WINDOW)
    while timestamps and timestamps[0] < (current_time - TIME_WINDOW):
        timestamps.popleft()
    
    # Atualiza o mock com a lista limpa (necessário para a atomicidade simulada)
    # Nota: Em um ambiente real, o Redis faria isso atomicamente.
    redis_mock.store[ip] = deque(timestamps, maxlen=RATE_LIMIT)
    
    if len(timestamps) < RATE_LIMIT:
        # Permitido
        redis_mock.add_timestamp(ip, current_time)
        return True, 200, 0.0
    else:
        # Rejeitado
        # Calcula o tempo de espera até que o timestamp mais antigo saia da janela
        oldest_timestamp = timestamps[0]
        wait_time = (oldest_timestamp + TIME_WINDOW) - current_time
        return False, 429, max(0.0, wait_time)

# --- SIMULADOR DE REQUISIÇÕES ---
def simulate_requests(ip, total_requests, interval):
    allowed_count = 0
    rejected_count = 0
    redis_mock = MockRedis()
    
    print(f"\n--- Testando IP {ip}: {total_requests} reqs em intervalo de {interval}s ---")
    
    for i in range(1, total_requests + 1):
        # Simula o tempo entre requisições
        if interval > 0:
            time.sleep(interval)
            
        is_allowed, status, retry_after = check_rate_limit(ip, redis_mock)
        
        if is_allowed:
            allowed_count += 1
            print(f"[{i}/{total_requests}] ✅ Permitido. Status: {status}. Retry-After: {retry_after:.1f}s")
        else:
            rejected_count += 1
            print(f"[{i}/{total_requests}] ❌ Rejeitado. Status: {status}. Retry-After: {retry_after:.1f}s")
            
    print(f"RESUMO IP {ip}: Permitidos={allowed_count}, Rejeitados={rejected_count}")
    return allowed_count, rejected_count

# --- EXECUÇÃO PRINCIPAL ---
try:
    # Teste 1: Dentro do limite (5 reqs em 0.2s)
    print("=====================================================")
    print("TESTE 1: Dentro do Limite (5 reqs em 0.2s)")
    allowed1, rejected1 = simulate_requests("192.168.1.1", 5, 0.2) 
    
    # Teste 2: Excedendo o limite (Burst: 10 reqs em 0.1s)
    print("\n=====================================================")
    print("TESTE 2: Excedendo o Limite (Burst: 10 reqs em 0.1s)")
    allowed2, rejected2 = simulate_requests("192.168.1.2", 10, 0.1)
    
    # Verificação de Sucesso (Critério de Sucesso)
    # Teste 1: Deve permitir 5 e rejeitar 0
    assert allowed1 == 5 and rejected1 == 0, "Teste 1 falhou: Não permitiu 5 requisições dentro do limite."
    # Teste 2: Deve permitir 5 e rejeitar 5
    assert allowed2 == 5 and rejected2 == 5, "Teste 2 falhou: Não rejeitou os 5 excedentes (429)."
    
    print("\n=====================================================")
    print("VERIFICAÇÃO FINAL: CRITÉRIO DE SUCESSO ATENDIDO.")
    print("O sistema rejeitou 100% das requisições excedentes (5 de 10 no Teste 2) com a resposta conceitual 429 e Retry-After.")
    
except AssertionError as e:
    print(f"\nFALHA CRÍTICA DE TESTE: {e}")
    exit(1)
except Exception as e:
    print(f"\nERRO INESPERADO DURANTE EXECUÇÃO: {e}")
    exit(1)

print("Execução concluída com sucesso.")