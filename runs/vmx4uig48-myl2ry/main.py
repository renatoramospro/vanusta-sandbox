import asyncio
import time
import random
from collections import deque
import statistics

# --- Configurações do Sistema ---
BUFFER_CAPACITY = 10  # Buffer Bounded (evita vazamento de memória)
TARGET_LATENCY_95MS = 50  # ms
TARGET_LATENCY_MAX_MS = 100 # ms
SIMULATION_DURATION = 5 # CORREÇÃO: Reduzido de 30s para 5s para evitar timeout

# --- Componentes ---

class BoundedBuffer:
    """Buffer limitado que implementa o backpressure implícito (bloqueio no put)."""
    def __init__(self, capacity):
        self.capacity = capacity
        self.queue = deque()
        self.lock = asyncio.Lock()

    async def put(self, item):
        """Espera se o buffer estiver cheio (Backpressure)."""
        async with self.lock:
            while len(self.queue) >= self.capacity:
                # Espera até que um item seja consumido
                await asyncio.sleep(0.001) 
            self.queue.append(item)
        return True

    async def get(self):
        """Puxa um item (Modelo Pull-Based). Espera se estiver vazio."""
        async with self.lock:
            while not self.queue:
                # Espera até que um item seja produzido
                await asyncio.sleep(0.001)
            item = self.queue.popleft()
        return item

class Producer:
    """Simula a produção de mensagens em taxa variável."""
    def __init__(self, buffer: BoundedBuffer, base_rate_per_sec: float):
        self.buffer = buffer
        self.base_rate = base_rate_per_sec
        self.total_produced = 0

    async def run(self, duration: int):
        start_time = time.time()
        print(f"PRODUTOR: Iniciado com taxa base de {self.base_rate:.2f} msg/s.")
        while time.time() - start_time < duration:
            # Simulação de pico: 3x a taxa base durante a simulação
            current_rate = self.base_rate * 3.0 
            
            # Tempo de espera baseado na taxa de pico
            delay = 1.0 / current_rate if current_rate > 0 else 0.01
            
            # Produz um item e aplica backpressure
            await self.buffer.put(time.time())
            self.total_produced += 1
            await asyncio.sleep(delay)
        print(f"PRODUTOR: Finalizado. Total produzido: {self.total_produced}")

class Consumer:
    """Simula o consumo de mensagens com latência fixa."""
    def __init__(self, buffer: BoundedBuffer, processing_time_ms: float):
        self.buffer = buffer
        self.processing_time = processing_time_ms / 1000.0 # em segundos
        self.latencies = []
        self.total_consumed = 0

    async def run(self, duration: int):
        start_time = time.time()
        print(f"CONSUMIDOR: Iniciado com tempo de processamento de {self.processing_time * 1000:.0f}ms.")
        while time.time() - start_time < duration:
            # Modelo Pull-Based: Puxa um item
            arrival_time = await self.buffer.get()
            
            # Simula processamento
            await asyncio.sleep(self.processing_time)
            
            # Mede latência (Tempo de consumo - Tempo de chegada)
            latency = (time.time() - arrival_time) * 1000 # em ms
            self.latencies.append(latency)
            self.total_consumed += 1
        print(f"CONSUMIDOR: Finalizado. Total consumido: {self.total_consumed}")

async def main():
    # Configurações de teste
    BASE_RATE_PER_SEC = 10.0 # Taxa média
    CONSUMER_PROCESSING_TIME_MS = 20.0 # Tempo de processamento do consumidor (20ms < 50ms SLA)
    
    buffer = BoundedBuffer(BUFFER_CAPACITY)
    
    producer = Producer(buffer, BASE_RATE_PER_SEC)
    consumer = Consumer(buffer, CONSUMER_PROCESSING_TIME_MS)
    
    # Executa Produtor e Consumidor concorrentemente
    producer_task = asyncio.create_task(producer.run(SIMULATION_DURATION))
    consumer_task = asyncio.create_task(consumer.run(SIMULATION_DURATION))
    
    await asyncio.gather(producer_task, consumer_task)

    # --- Verificação do Critério de Sucesso ---
    if not consumer.latencies:
        print("ERRO: Nenhum dado de latência coletado.")
        return

    latencies = consumer.latencies
    p95 = statistics.quantiles(latencies, n=100)[94] # 95º percentil
    max_latency = max(latencies)
    
    print("\n--- RESULTADOS DE PERFORMANCE ---")
    print(f"Total de amostras de latência: {len(latencies)}")
    print(f"Latência 95º Percentil (P95): {p95:.2f}ms")
    print(f"Latência Máxima: {max_latency:.2f}ms")
    
    # Verificação do Critério de Sucesso
    success = p95 < TARGET_LATENCY_95MS and max_latency < TARGET_LATENCY_MAX_MS
    print(f"\nCRITÉRIO DE SUCESSO ATENDIDO (P95 < {TARGET_LATENCY_95MS}ms e Max < {TARGET_LATENCY_MAX_MS}ms): {success}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSimulação interrompida pelo usuário.")