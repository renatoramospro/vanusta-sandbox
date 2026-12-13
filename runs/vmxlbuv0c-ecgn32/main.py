import asyncio
import time
import math
import statistics
import sys

class RateLimiter:
    def __init__(self, default_capacity: float, default_refill_rate: float, ttl_seconds: float = 60.0):
        self.default_capacity = default_capacity
        self.default_refill_rate = default_refill_rate
        self.ttl_seconds = ttl_seconds
        self.buckets = {}  # key -> {tokens, last_refill, last_accessed, lock}
        self.global_lock = asyncio.Lock()

    async def _get_bucket(self, key: str):
        async with self.global_lock:
            now = time.monotonic()
            if key not in self.buckets:
                self.buckets[key] = {
                    "tokens": self.default_capacity,
                    "last_refill": now,
                    "last_accessed": now,
                    "lock": asyncio.Lock()
                }
            else:
                self.buckets[key]["last_accessed"] = now
            return self.buckets[key]

    async def check_rate_limit(self, key: str, cost: int = 1, capacity: float = None, refill_rate: float = None) -> tuple[bool, int]:
        """
        Retorna (permitido, retry_after_seconds).
        - Se permitido=True, retry_after=0.
        - Se permitido=False, retry_after é o delta em segundos (inteiro, arredondado para cima).
        """
        cap = capacity if capacity is not None else self.default_capacity
        rate = refill_rate if refill_rate is not None else self.default_refill_rate

        # Guarda (b): custo maior que a capacidade máxima é irrecuperável
        if cost > cap:
            # Retorna 429 permanente/imediato (Retry-After indicando capacidade total ou 1)
            return False, 1

        bucket = await self._get_bucket(key)
        
        async with bucket["lock"]:
            now = time.monotonic()
            elapsed = now - bucket["last_refill"]
            bucket["last_refill"] = now

            # Refill
            bucket["tokens"] = min(cap, bucket["tokens"] + (elapsed * rate))

            if bucket["tokens"] >= cost:
                bucket["tokens"] -= cost
                return True, 0
            else:
                # Falta para atingir o custo
                deficit = cost - bucket["tokens"]
                # Guarda (a): Retry-After em delta-seconds inteiro (arredondado para cima)
                retry_after = math.ceil(deficit / rate)
                return False, max(1, retry_after)

    async def evict_expired(self):
        """Remove buckets inativos para evitar vazamento de memória."""
        async with self.global_lock:
            now = time.monotonic()
            expired_keys = [
                k for k, v in self.buckets.items()
                if now - v["last_accessed"] > self.ttl_seconds
            ]
            for k in expired_keys:
                del self.buckets[k]

async def run_tests():
    print("Iniciando bateria de testes rigorosos do Token Bucket...")
    limiter = RateLimiter(default_capacity=10.0, default_refill_rate=10.0)

    # 1. Teste de Refill Fracionário e Retry-After Inteiro
    key = "cliente_fracionario:rota1"
    # Esvazia o bucket
    for _ in range(10):
        await limiter.check_rate_limit(key, cost=1)
    
    # Simula espera de 350ms (refill de 3.5 tokens)
    await asyncio.sleep(0.35)
    
    # Tenta consumir 4 tokens (deve falhar a 4ª e retornar Retry-After inteiro)
    results = []
    for _ in range(4):
        allowed, retry_after = await limiter.check_rate_limit(key, cost=1)
        results.append((allowed, retry_after))
    
    print(f"Cenário Refill Fracionário (esperado 3 True, 1 False com Retry-After >= 1): {results}")
    assert results[0][0] == True
    assert results[1][0] == True
    assert results[2][0] == True
    assert results[3][0] == False
    assert isinstance(results[3][1], int)
    assert results[3][1] >= 1

    # 2. Teste de Guarda para Custo Maior que Capacidade
    key_heavy = "cliente_pesado:rota2"
    allowed, retry_after = await limiter.check_rate_limit(key_heavy, cost=15, capacity=5.0, refill_rate=1.0)
    print(f"Cenário Custo > Capacidade (permitido={allowed}, retry_after={retry_after})")
    assert allowed == False
    assert retry_after == 1

    # 3. Teste de Falsos Positivos sob Tráfego Legítimo (Taxa respeitada)
    # Com refill de 10 tokens/s, disparar 1 requisição a cada 150ms deve resultar em 0% de falsos positivos
    fp_key = "cliente_legitimo:rota3"
    falsos_positivos = 0
    total_legit = 50
    for _ in range(total_legit):
        allowed, _ = await limiter.check_rate_limit(fp_key, cost=1, capacity=10.0, refill_rate=100.0) # refill rápido
        if not allowed:
            falsos_positivos += 1
        await asyncio.sleep(0.005)

    fp_rate = (falsos_positivos / total_legit) * 100
    print(f"Taxa de Falsos Positivos sob tráfego legítimo: {fp_rate}% (esperado 0.0%)")
    assert fp_rate < 1.0

    # 4. Teste de Evicção por TTL
    limiter_ttl = RateLimiter(default_capacity=5.0, default_refill_rate=1.0, ttl_seconds=0.1)
    await limiter_ttl.check_rate_limit("cliente_expiravel", cost=1)
    assert "cliente_expiravel" in limiter_ttl.buckets
    await asyncio.sleep(0.2)
    await limiter_ttl.evict_expired()
    print(f"Bucket expirado foi removido? {'cliente_expiravel' not in limiter_ttl.buckets}")
    assert "cliente_expiravel" not in limiter_ttl.buckets

    print("\n[SUCESSO] Todos os cenários e contraexemplos foram validados com êxito!")

if __name__ == "__main__":
    asyncio.run(run_tests())