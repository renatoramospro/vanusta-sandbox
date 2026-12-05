import redis
import time
from collections import defaultdict

# Configuração do limite
RATE_LIMIT = 5  # req/s
WINDOW_SECONDS = 1
REDIS_HOST = 'localhost'
REDIS_PORT = 6379

def get_redis_client():
    """Tenta conectar ao Redis. Lança exceção se falhar, para simular ambiente real."""
    try:
        r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        r.ping()
        return r
    except redis.exceptions.ConnectionError as e:
        print(f"ERRO: Não foi possível conectar ao Redis em {REDIS_HOST}:{REDIS_PORT}. Por favor, inicie o servidor Redis.")
        print(f"Detalhe do erro: {e}")
        exit(1)

def check_rate_limit(r: redis.Redis, ip_address: str) -> tuple[bool, int]:
    """
    Implementa o Rate Limiting usando a lógica de janela deslizante (simulada com INCR e EXPIRE).
    Retorna (is_allowed, retry_after_seconds).
    """
    key = f"rate_limit:{ip_address}"
    
    # Usamos um pipeline/transação para atomicidade (simulando Lua script)
    pipe = r.pipeline()
    pipe.incr(key)
    pipe.expire(key, WINDOW_SECONDS)
    
    # Executa as operações atômicas
    results = pipe.execute()
    current_count = results[0]
    
    if current_count > RATE_LIMIT:
        # Calcula o tempo restante na janela (aproximação simples)
        ttl = r.ttl(key)
        retry_after = max(1, ttl) # Garante pelo menos 1 segundo de espera
        return False, retry_after
    else:
        return True, 0

def simulate_requests(ip: str, num_requests: int, interval: float):
    """Simula uma série de requisições com intervalo definido."""
    print(f"\n--- Simulação para IP: {ip} ({num_requests} requisições) ---")
    allowed_count = 0
    rejected_count = 0
    
    start_time = time.time()
    
    for i in range(num_requests):
        # Espera o intervalo definido entre requisições
        if interval > 0:
            time.sleep(interval)
            
        is_allowed, retry_after = check_rate_limit(redis_client, ip)
        
        if is_allowed:
            allowed_count += 1
            print(f"Req {i+1}: ✅ Permitido. (Contagem atual: {redis_client.get(f'rate_limit:{ip}')})")
        else:
            rejected_count += 1
            print(f"Req {i+1}: ❌ REJEITADO (429). Tentar novamente em {retry_after}s.")
            
    end_time = time.time()
    print(f"\n[RESUMO] Tempo total: {end_time - start_time:.2f}s | Permitidos: {allowed_count} | Rejeitados: {rejected_count}")
    
    # Verifica o critério de sucesso: 100% das excedentes são rejeitadas com 429
    assert rejected_count > 0, "Falha no teste: Nenhuma requisição foi rejeitada quando deveria."
    assert allowed_count <= RATE_LIMIT, "Falha no teste: Mais requisições permitidas que o limite."


if __name__ == "__main__":
    redis_client = get_redis_client()
    
    # Limpa chaves anteriores para um teste limpo
    redis_client.delete("rate_limit:192.168.1.1")
    
    # --- Teste 1: Dentro do limite (5 req em 1s) ---
    print("=====================================================")
    print("TESTE 1: Dentro do Limite (5 req em 1s)")
    # Intervalo de 0.2s permite 5 requisições em 1s (5 * 0.2 = 1.0s)
    simulate_requests("192.168.1.1", 5, 0.2) 
    
    # --- Teste 2: Excedendo o limite (Burst Test) ---
    print("\n=====================================================")
    print("TESTE 2: Excedendo o Limite (Burst: 10 req em 0.1s)")
    # Intervalo de 0.1s permite 10 requisições em 1s, mas o limite é 5.
    # Esperamos 5 permitidos e 5 rejeitados (429).
    simulate_requests("192.168.1.2", 10, 0.1)
    
    # Limpeza final
    redis_client.delete("rate_limit:192.168.1.1")
    redis_client.delete("rate_limit:192.168.1.2")
    print("\nExecução concluída com sucesso.")