import asyncio
import time
import random
from collections import deque
import statistics

# --- Configurações do Sistema ---
BUFFER_CAPACITY = 10  # Buffer Bounded (evita vazamento de memória)
TARGET_LATENCY_95MS = 50  # ms
TARGET_LATENCY_MAX_MS = 100 # ms
SIMULATION_DURATION = 5 # Mantido em 5s para garantir conclusão no ambiente de teste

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
                # Espera cooperativamente até que um item seja consumido
                await asyncio.sleep(0.001) 
            self.queue.append(item)
        return True

    async def get(self):
        """Puxa um item (Modelo Pull-Based). Espera se estiver vazio."""
        async with self.lock:
            while not self.queue:
                # Espera cooperativamente até que um item seja produzido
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
        self.processing_time_ms = processing_time_ms / 1000.0 # Converter para segundos
        self.total_consumed = 0
        self.latencies = [] # Armazena o tempo total (consumo - produção)

    async def run(self, duration: int):
        start_time = time.time()
        print(f"CONSUMIDOR: Iniciado com tempo de processamento de {self.processing_time_ms*1000:.1f}ms.")
        while time.time() - start_time < duration:
            try:
                # Modelo Pull-Based: Consome apenas quando pronto
                arrival_time = await self.buffer.get()
                
                # Simula o trabalho do consumidor
                await asyncio.sleep(self.processing_time_ms)
                
                completion_time = time.time()
                latency = completion_time - arrival_time
                self.latencies.append(latency * 1000) # Armazena em ms
                
                self.total_consumed += 1
            except asyncio.CancelledError:
                break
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
    # Usando numpy ou implementando quantiles manualmente, mas para simplicidade do padrão:
    latencies.sort()
    p95_index = int(len(latencies) * 0.95) - 1
    p95 = latencies[p95_index] if p95_index >= 0 else 0
    max_latency = latencies[-1]
    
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