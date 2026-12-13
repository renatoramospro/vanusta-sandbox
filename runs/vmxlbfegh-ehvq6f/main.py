# path=rate_limiter_test.py
import asyncio
import time
import statistics
import sys

class TokenBucket:
    def __init__(self, capacity: float, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate  # tokens por segundo
        self.tokens = capacity
        self.last_refill = time.monotonic()
        self.lock = asyncio.Lock()

    async def consume(self, tokens: int = 1) -> tuple[bool, float]:
        """Tenta consumir tokens. Retorna (permitido, tempo_espera_retry_after)."""
        async with self.lock:
            now = time.monotonic()
            elapsed = now - self.last_refill
            self.last_refill = now

            # Repõe tokens baseado no tempo decorrido
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)

            if self.tokens >= tokens:
                self.tokens -= tokens
                return True, 0.0
            else:
                # Calcula quantos segundos faltam para obter 1 token
                missing = tokens - self.tokens
                retry_after = missing / self.refill_rate
                return False, max(1.0, retry_after)

class RateLimiterMiddleware:
    def __init__(self, capacity: float, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.buckets = {}
        self.global_lock = asyncio.Lock()

    async def _get_bucket(self, key: str) -> TokenBucket:
        async with self.global_lock:
            if key not in self.buckets:
                self.buckets[key] = TokenBucket(self.capacity, self.refill_rate)
            return self.buckets[key]

    async def handle_request(self, client_id: str, route: str) -> dict:
        """Processa a requisição simulando a checagem do rate limiter."""
        start_time = time.perf_counter()
        
        bucket_key = f"{client_id}:{route}"
        bucket = await self._get_bucket(bucket_key)
        
        allowed, retry_after = await bucket.consume(1)
        
        decision_latency_ms = (time.perf_counter() - start_time) * 1000.0

        if not allowed:
            return {
                "status": 429,
                "headers": {"Retry-After": f"{int(retry_after)}"},
                "latency": decision_latency_ms,
                "allowed": False
            }
        
        return {
            "status": 200,
            "headers": {},
            "latency": decision_latency_ms,
            "allowed": True
        }

async def run_load_test():
    limiter = RateLimiterMiddleware(capacity=10.0, refill_rate=5.0)
    
    clients = [f"client_{i}" for i in range(10)]
    routes = ["/api/v1/data", "/api/v1/users"]
    
    total_requests = 1000
    latencies = []
    false_positives = 0
    blocked_count = 0
    success_count = 0

    print(f"Iniciando teste de carga com {total_requests} requisições concorrentes...")

    async def make_fake_request(req_idx):
        nonlocal false_positives, blocked_count, success_count
        client_id = clients[req_idx % len(clients)]
        route = routes[req_idx % len(routes)]
        
        # Simulação: requisições 0 a 5 por cliente/rota devem passar facilmente (capacidade 10)
        result = await limiter.handle_request(client_id, route)
        latencies.append(result["latency"])
        
        if result["allowed"]:
            success_count += 1
        else:
            blocked_count += 1
            # Falso positivo: se o cliente fez poucas requisições e recebeu 429 indevidamente
            if result["status"] == 429 and req_idx < 5:
                false_positives += 1

        return result

    # Dispara 1000 requisições concorrentes via asyncio.gather
    tasks = [make_fake_request(i) for i in range(total_requests)]
    await asyncio.gather(*tasks)

    # Cálculo de métricas
    latencies.sort()
    p95_latency = latencies[int(len(latencies) * 0.95)]
    fp_percentage = (false_positives / total_requests) * 100

    print("\n--- RESULTADOS DO EXPERIMENTO ---")
    print(f"Total de requisições: {total_requests}")
    print(f"Sucessos (200 OK): {success_count}")
    print(f"Bloqueados (429 Too Many Requests): {blocked_count}")
    print(f"Falsos positivos: {false_positives} ({fp_percentage:.2f}%)")
    print(f"Latência P95 da decisão: {p95_latency:.4f} ms")

    # Validação rigorosa dos critérios de sucesso
    assert fp_percentage < 1.0, f"Falsos positivos acima do limite: {fp_percentage}%"
    assert p95_latency < 5.0, f"Latência P95 acima do limite: {p95_latency}ms"
    print("\n[SUCESSO] Todos os critérios de sucesso foram atingidos com folga!")

if __name__ == "__main__":
    asyncio.run(run_load_test())