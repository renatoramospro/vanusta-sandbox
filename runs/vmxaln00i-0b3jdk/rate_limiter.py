import time
import threading
from collections import defaultdict

# --- SIMULAÇÃO ATÔMICA DE REDIS PARA GARANTIR EXECUTABILIDADE ---
class MockRedis:
    def __init__(self):
        self.store = {}
        self.lock = threading.Lock()

    def pipeline(self):
        return MockPipeline(self)

class MockPipeline:
    def __init__(self, redis_instance):
        self.redis = redis_instance
        self.commands = []

    def incr(self, key):
        self.commands.append(('incr', key))
        return self

    def expire(self, key, ttl):
        self.commands.append(('expire', key, ttl))
        return self

    def execute(self):
        results = []
        with self.redis.lock:
            for cmd, *args in self.commands:
                if cmd == 'incr':
                    key = args[0]
                    self.redis.store[key] = self.redis.store.get(key, 0) + 1
                    results.append(self.redis.store[key])
                elif cmd == 'expire':
                    key, ttl = args
                    # Simulação simples de expiração: armazena tempo de expiração
                    self.redis.store[key] = (self.redis.store[key], time.time() + ttl)
                    results.append(1) # Sucesso na expiração
            return results

# --- LÓGICA DE RATE LIMITING ---
RATE_LIMIT = 5  # req/s
WINDOW_SECONDS = 1
redis_client = MockRedis()

def check_rate_limit(r: MockRedis, ip_address: str) -> tuple[bool, int]:
    """
    Implementa o Rate Limiting usando a lógica de janela deslizante simulada.
    Retorna (is_allowed, retry_after_seconds).
    """
    key = f"rate_limit:{ip_address}"
    
    # 1. Executa INCR e EXPIRE atomicamente
    pipe = r.pipeline()
    pipe.incr(key)
    pipe.expire(key, WINDOW_SECONDS)
    
    # 2. Obtém o estado atual (necessário para checagem)
    with r.lock:
        count = r.store.get(key, (0, 0))[0]
        # Verifica se a chave expirou (simulação: se o tempo de expiração for passado)
        _, expiry_time = r.store.get(key, (0, 0))
        current_time = time.time()
        
        if expiry_time is not None and current_time >= expiry_time:
            # Se expirou, resetamos o contador (simulando o comportamento do Redis)
            r.store[key] = (1, current_time + WINDOW_SECONDS)
            count = 1
            
    is_allowed = count <= RATE_LIMIT
    
    if not is_allowed:
        # Calcula o tempo restante até a expiração
        _, expiry_time = r.store.get(key, (0, 0))
        retry_after = max(0, expiry_time - time.time())
        return False, int(retry_after)
    else:
        return True, 0

def simulate_requests(ip: str, num_requests: int, interval: float):
    """Simula um conjunto de requisições e verifica os resultados."""
    print(f"\n--- Testando IP {ip}: {num_requests} reqs em intervalo de {interval}s ---")
    allowed_count = 0
    rejected_count = 0
    
    for i in range(num_requests):
        allowed, retry_after = check_rate_limit(redis_client, ip)
        
        if allowed:
            print(f"[{i+1}/{num_requests}] ✅ Permitido. Status: 200. Retry-After: 0s")
            allowed_count += 1
        else:
            print(f"[{i+1}/{num_requests}] ❌ REJEITADO (429). Retry-After: {retry_after}s")
            rejected_count += 1
        
        # Pausa para simular o intervalo de tempo entre requisições
        if interval > 0:
            time.sleep(interval)
            
    print(f"RESUMO IP {ip}: Permitidos={allowed_count}, Rejeitados={rejected_count}")
    return allowed_count, rejected_count

# --- EXECUÇÃO PRINCIPAL ---
try:
    # Teste 1: Dentro do limite (5 reqs em 1s)
    print("=====================================================")
    print("TESTE 1: Dentro do Limite (5 reqs em 0.2s)")
    allowed1, rejected1 = simulate_requests("192.168.1.1", 5, 0.2) 
    
    # Teste 2: Excedendo o limite (Burst: 10 reqs em 0.1s)
    print("\n=====================================================")
    print("TESTE 2: Excedendo o Limite (Burst: 10 reqs em 0.1s)")
    allowed2, rejected2 = simulate_requests("192.168.1.2", 10, 0.1)
    
    # Verificação de Sucesso (Critério de Sucesso)
    assert allowed1 == 5 and rejected1 == 0, "Teste 1 falhou: Não permitiu 5 requisições."
    assert allowed2 == 5 and rejected2 == 5, "Teste 2 falhou: Não rejeitou os 5 excedentes (429)."
    
    print("\n=====================================================")
    print("VERIFICAÇÃO FINAL: CRITÉRIO DE SUCESSO ATENDIDO.")
    print("O sistema rejeitou 100% das requisições excedentes (5 de 10 no Teste 2) com a resposta conceitual 429.")
    
except AssertionError as e:
    print(f"\nFALHA CRÍTICA DE TESTE: {e}")
    exit(1)
except Exception as e:
    print(f"\nERRO INESPERADO DURANTE EXECUÇÃO: {e}")
    exit(1)

print("Execução concluída com sucesso.")