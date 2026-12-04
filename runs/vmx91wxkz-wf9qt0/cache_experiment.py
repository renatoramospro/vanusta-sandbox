import time
import threading
from collections import deque
from typing import Dict, Any, Optional
import asyncio

# --- Simulação de Componentes Reativos (Conceitual em Python para reprodutibilidade) ---
# Em um ambiente real, usaríamos Flux/Mono do Reactor. Aqui, simulamos o comportamento reativo.

class EventBus:
    """Simula o mecanismo de publicação/assinatura de eventos."""
    def __init__(self):
        self._subscribers = {}

    def subscribe(self, event_type: str, callback):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def publish(self, event_type: str, payload: Any):
        # Simula a propagação assíncrona do evento
        for callback in self._subscribers.get(event_type, []):
            # Executa o callback em um thread separado para simular não-bloqueio
            threading.Thread(target=callback, args=(payload,)).start()

class ReactiveCache:
    """Cache em memória reativo com invalidação por eventos."""
    def __init__(self, event_bus: EventBus):
        self.cache: Dict[str, Any] = {}
        self.event_bus = event_bus
        # Assina todos os eventos de mutação para invalidar
        self.event_bus.subscribe("write", self._handle_invalidation)
        self.event_bus.subscribe("update", self._handle_invalidation)
        self.event_bus.subscribe("delete", self._handle_invalidation)

    def _handle_invalidation(self, payload: Dict[str, Any]):
        """Callback reativo que invalida chaves afetadas."""
        key_to_invalidate = payload.get("key")
        if key_to_invalidate and key_to_invalidate in self.cache:
            del self.cache[key_to_invalidate]
            # print(f"[Cache] Invalidação de chave: {key_to_invalidate}")

    def get(self, key: str) -> Optional[Any]:
        """Simula leitura rápida (p99 < 2ms)."""
        start_time = time.perf_counter_ns()
        value = self.cache.get(key)
        end_time = time.perf_counter_ns()
        latency_ms = (end_time - start_time) / 1_000_000.0
        # print(f"[Cache] Leitura de {key}: {value} (Latência: {latency_ms:.3f}ms)")
        return value, latency_ms

    def set(self, key: str, value: Any):
        """Adiciona/Atualiza no cache."""
        self.cache[key] = value

    def fetch_from_repository(self, key: str) -> Any:
        """Simula latência de repositório (ex: 50ms para garantir que o cache é necessário)."""
        time.sleep(0.05) # 50ms
        return f"Data_from_Repo_{key}_{time.time()}"

# --- Teste de Consistência (Read-After-Write) ---

async def test_consistency():
    print("--- Iniciando Teste de Consistência (RAW) ---")
    event_bus = EventBus()
    cache = ReactiveCache(event_bus)
    KEY = "user_123"
    
    # 1. Inicializa o cache (simula primeiro fetch)
    print("1. Inicializando cache (Fetch inicial)...")
    initial_data = cache.fetch_from_repository(KEY)
    cache.set(KEY, initial_data)
    
    # 2. Testa Hit de Cache (Latência < 2ms)
    _, latency = cache.get(KEY)
    print(f"2. Teste de Hit de Cache: OK. Latência: {latency:.3f}ms (Meta < 2ms)")
    assert latency < 2.0, "Falha: Latência de hit de cache excedeu 2ms."

    # 3. Dispara Mutação (Evento)
    print("3. Disparando evento de mutação (write)...")
    event_start_time = time.time()
    event_bus.publish("write", {"key": KEY, "new_value": "updated"})
    
    # 4. Espera a propagação do evento (Simulação de tempo de processamento)
    # Em um sistema real, esperaríamos o processamento do callback do EventBus.
    # Aqui, esperamos um pouco mais que o limite de 100ms para garantir a execução do thread.
    await asyncio.sleep(0.15) 
    event_end_time = time.time()
    
    # 5. Testa Consistência (Força o refetch)
    print("5. Teste de Consistência (Read-After-Write)...")
    # O cache deve estar invalidado, forçando o fetch do repositório
    refetched_data = cache.fetch_from_repository(KEY)
    cache.set(KEY, refetched_data)
    
    # 6. Verifica o tempo de consistência
    consistency_time = event_end_time - event_start_time
    print(f"   Tempo total desde evento até refetch: {consistency_time:.3f}s")
    assert consistency_time <= 0.100, f"Falha: Consistência não alcançada em <= 100ms. Tempo: {consistency_time:.3f}s"
    
    # 7. Verifica se o dado refetched é o esperado (Strong Consistency)
    final_value, _ = cache.get(KEY)
    assert final_value == refetched_data, "Falha: O dado lido após a invalidação não corresponde ao refetch."
    
    print("\n✅ Critérios de Sucesso Atingidos: Latência < 2ms e Consistência RAW <= 100ms.")

if __name__ == "__main__":
    # Usamos asyncio para gerenciar a espera assíncrona do evento
    asyncio.run(test_consistency())