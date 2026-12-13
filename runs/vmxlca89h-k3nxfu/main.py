import asyncio
import time
import math

class TokenBucket:
    def __init__(self, capacity: float, refill_rate: float):
        self.capacity = float(capacity)
        self.refill_rate = float(refill_rate)
        self.tokens = float(capacity)  # Inicializa cheio para tráfego legítimo em regime permanente
        self.last_refill = time.monotonic()
        self.lock = asyncio.Lock()

    async def consume(self, cost: float = 1.0) -> tuple[bool, int]:
        async with self.lock:
            now = time.monotonic()
            elapsed = now - self.last_refill
            self.last_refill = now

            # Refill
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)

            # Guarda para custo maior que a capacidade (requisição impossível)
            if cost > self.capacity:
                return False, -1  # -1 indica requisição permanentemente inviável para esta rota/capacity

            if self.tokens >= cost:
                self.tokens -= cost
                return True, 0
            else:
                deficit = cost - self.tokens
                retry_after = math.ceil(deficit / self.refill_rate)
                return False, max(1, retry_after)

class RateLimiter:
    def __init__(self, default_capacity: float = 10.0, default_refill_rate: float = 5.0, ttl_seconds: float = 60.0):
        self.default_capacity = default_capacity
        self.default_refill_rate = default_refill_rate
        self.ttl_seconds = ttl_seconds
        self.buckets: dict[str, TokenBucket] = {}
        self.last_accessed: dict[str, float] = {}
        self.global_lock = asyncio.Lock()

    async def _get_bucket(self, key: str) -> TokenBucket:
        async with self.global_lock:
            now = time.monotonic()
            self.last_accessed[key] = now
            if key not in self.buckets:
                self.buckets[key] = TokenBucket(self.default_capacity, self.default_refill_rate)
            return self.buckets[key]

    async def check_rate_limit(self, cliente_id: str, rota: str, cost: float = 1.0) -> tuple[bool, int]:
        key = f"{cliente_id}:{rota}"
        bucket = await self._get_bucket(key)
        return await bucket.consume(cost)

    async def evict_expired(self):
        async with self.global_lock:
            now = time.monotonic()
            expired_keys = [
                k for k, last_t in self.last_accessed.items()
                if now - last_t > self.ttl_seconds
            ]
            for k in expired_keys:
                self.buckets.pop(k, None)
                self.last_accessed.pop(k, None)

async def run_tests():
    print("Iniciando bateria de testes rigorosos do Token Bucket...")
    limiter = RateLimiter(default_capacity=5.0, default_refill_rate=2.0, ttl_seconds=1.0)

    # 1. Teste de Refill Fracionário
    bucket_frac = TokenBucket(capacity=5.0, refill_rate=10.0)
    bucket_frac.tokens = 0.0 # Esvazia
    res1 = await bucket_frac.consume(1.0) # Precisa de 0.1s -> arredonda para 1s
    res2 = await bucket_frac.consume(1.0)
    res3 = await bucket_frac.consume(1.0)
    res4 = await bucket_frac.consume(1.0) # Deve falhar com retry_after >= 1
    print(f"Cenário Refill Fracionário: {[res1[0], res2[0], res3[0], res4[0]]}, Retry-After de falha: {res4[1]}")
    assert res4[0] is False and res4[1] >= 1

    # 2. Teste Custo > Capacidade
    allowed, retry_after = await limiter.check_rate_limit("client_x", "/heavy", cost=10.0)
    print(f"Cenário Custo > Capacidade: permitido={allowed}, retry_after={retry_after}")
    assert allowed is False and retry_after == -1

    # 3. Teste de Falsos Positivos sob Tráfego Legítimo (Taxa Sustentável)
    # Com bucket inicializado cheio e requisições espaçadas exatamente na taxa de refill
    falsos_positivos = 0
    total_legit = 50
    client_legit = "client_legit_user"
    rota_legit = "/api/data"
    
    # Garante bucket cheio inicialmente
    b = await limiter._get_bucket(f"{client_legit}:{rota_legit}")
    b.tokens = b.capacity

    for _ in range(total_legit):
        allowed, _ = await limiter.check_rate_limit(client_legit, rota_legit, cost=1.0)
        if not allowed:
            falsos_positivos += 1
        # Simula intervalo compatível com o refill_rate (5.0 tokens/s -> 0.2s por token)
        await asyncio.sleep(0.2)

    fp_rate = (falsos_positivos / total_legit) * 100
    print(f"Taxa de Falsos Positivos sob tráfego legítimo: {fp_rate}% (esperado < 1.0%)")
    assert fp_rate < 1.0

    # 4. Teste de Evicção por TTL
    limiter_ttl = RateLimiter(default_capacity=5.0, default_refill_rate=1.0, ttl_seconds=0.05)
    await limiter_ttl.check_rate_limit("cliente_expiravel", "/rota", cost=1)
    assert "cliente_expiravel:/rota" in limiter_ttl.buckets
    await asyncio.sleep(0.1)
    await limiter_ttl.evict_expired()
    print(f"Bucket expirado foi removido? {'cliente_expiravel:/rota' not in limiter_ttl.buckets}")
    assert "cliente_expiravel:/rota" not in limiter_ttl.buckets

    print("\n[SUCESSO] Todos os cenários, contraexemplos e critérios validados com êxito!")

if __name__ == "__main__":
    asyncio.run(run_tests())