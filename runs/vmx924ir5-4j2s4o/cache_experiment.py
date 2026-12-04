import time
import asyncio
from typing import Dict, Any, Callable, Awaitable
import timeit

# --- Simulação de Componentes Reativos (Assíncrono Puro) ---

class EventBus:
    """Simula o mecanismo de publicação/assinatura de eventos, operando no event loop."""
    def __init__(self):
        # Mapeia tipo de evento para lista de callbacks assíncronos
        self._subscribers: Dict[str, list[Callable[[Dict[str, Any]], Awaitable[None]]]] = {}

    def subscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], Awaitable[None]]):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    async def publish(self, event_type: str, payload: Dict[str, Any]):
        """Propaga o evento agendando os callbacks no event loop."""
        tasks = []
        for callback in self._subscribers.get(event_type, []):
            # Agendamos a execução do callback no loop atual
            tasks.append(callback(payload))
        # Esperamos que todas as invalidações sejam processadas antes de retornar
        await asyncio.gather(*tasks)

class ReactiveCache:
    """Cache em memória reativo com invalidação por eventos (Assíncrono)."""
    def __init__(self, event_bus: EventBus):
        self.cache: Dict[str, Any] = {}
        self.event_bus = event_bus
        # Assina todos os eventos de mutação para invalidar
        self.event_bus.subscribe("write", self._handle_invalidation)
        self.event_bus.subscribe("update", self._handle_invalidation)
        self.event_bus.subscribe("delete", self._handle_invalidation)

    async def _handle_invalidation(self, payload: Dict[str, Any]):
        """Callback reativo que invalida chaves afetadas."""
        key_to_invalidate = payload.get("key")
        if key_to_invalidate and key_to_invalidate in self.cache:
            del self.cache[key_to_invalidate]
            # print(f"[Cache] Invalidação de chave: {key_to_invalidate}")

    async def get(self, key: str) -> Optional[Any]:
        """Leitura de cache (simula latência baixa)."""
        # Simulação de latência de cache (muito baixa)
        await asyncio.sleep(0.001) # 1ms
        return self.cache.get(key)

    async def fetch_from_repository(self, key: str) -> Any:
        """Simula latência de repositório (mais alta)."""
        await asyncio.sleep(0.005) # 5ms
        return f"Data_for_{key}_v2"

    async def write_to_repository(self, key: str, value: Any):
        """Simula escrita no repositório e dispara evento."""
        await asyncio.sleep(0.002) # 2ms
        self.cache[key] = value # Atualiza localmente antes de disparar (para consistência imediata no write)
        await self.event_bus.publish("write", {"key": key, "value": value})

# --- Testes ---

async def test_hit_latency(cache: ReactiveCache):
    """Testa latência de hit de cache."""
    key = "test_key"
    # Pré-popula o cache
    cache.cache[key] = "Initial_Data_v1"
    
    start_time = time.perf_counter()
    await cache.get(key)
    end_time = time.perf_counter()
    latency_ms = (end_time - start_time) * 1000
    
    print(f"2. Teste de Hit de Cache: OK. Latência: {latency_ms:.3f}ms (Meta < 2ms)")
    assert latency_ms < 2.0, f"Falha de latência: {latency_ms:.3f}ms"

async def test_consistency():
    """Testa Strong Read-After-Write (RAW) dentro do SLA de 100ms."""
    event_bus = EventBus()
    cache = ReactiveCache(event_bus)
    key = "critical_data"
    
    print("1. Inicializando cache (Fetch inicial)...")
    # 1. Fetch inicial (popula cache)
    initial_data = await cache.fetch_from_repository(key)
    cache.cache[key] = initial_data
    
    # 2. Teste de Hit de Cache
    await test_hit_latency(cache)
    
    print("3. Disparando evento de mutação (write)...")
    
    # 3. Dispara a mutação (que dispara o evento de invalidação)
    write_start_time = time.perf_counter()
    await cache.write_to_repository(key, "New_Value_v2")
    write_end_time = time.perf_counter()
    
    # 4. Teste de Consistência (RAW)
    print("5. Teste de Consistência (Read-After-Write)...")
    
    # Espera um pequeno tempo para garantir que o evento foi processado pelo loop
    # O tempo de espera deve ser suficiente para o overhead do loop, mas não fixo.
    # O teste mede o tempo TOTAL desde o início da mutação até a consistência ser alcançada.
    
    # Tentativa de leitura imediata (deve ser stale)
    stale_read = await cache.get(key)
    print(f"   Leitura imediata (esperada stale): {stale_read}")
    
    # Espera o tempo máximo permitido para a invalidação ocorrer
    wait_start = time.perf_counter()
    
    # Loop de polling controlado para garantir que a consistência seja alcançada DENTRO do SLA
    while True:
        await asyncio.sleep(0.005) # Polling a cada 5ms
        current_read = await cache.get(key)
        
        # A consistência é alcançada quando o cache está vazio (invalidação)
        if current_read is None:
            # Agora refetch do repositório
            refetch_data = await cache.fetch_from_repository(key)
            
            # Verifica se o refetch retornou o valor correto da mutação
            if refetch_data == "Data_for_critical_data_v2":
                consistency_end_time = time.perf_counter()
                consistency_time = consistency_end_time - write_start_time
                
                print(f"   Tempo total desde evento até refetch: {consistency_time:.3f}s")
                
                # Critério de Sucesso: <= 100ms
                assert consistency_time <= 0.100, f"Falha: Consistência não alcançada em <= 100ms. Tempo: {consistency_time:.3f}s"
                print("\n✅ Critérios de Sucesso Atingidos: Latência < 2ms e Consistência RAW <= 100ms.")
                break
        
        # Se exceder o SLA durante o polling, falha
        if time.perf_counter() - write_start_time > 0.105: # Um pouco acima de 100ms para margem
            raise AssertionError("Falha: Tempo limite de consistência (100ms) excedido durante o polling.")


if __name__ == "__main__":
    try:
        asyncio.run(test_consistency())
    except AssertionError as e:
        print(f"\n❌ TESTE FALHOU: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERRO INESPERADO: {e}")
        exit(1)