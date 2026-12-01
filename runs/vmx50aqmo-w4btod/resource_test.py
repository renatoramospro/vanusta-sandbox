import asyncio
import time
import contextlib

# Simulação de um recurso que precisa de liberação determinística assíncrona (ex: conexão de DB)
class AsyncDeterministicResource:
    def __init__(self, resource_id):
        self.resource_id = resource_id
        self.is_acquired = True
        print(f"Resource {self.resource_id} ACQUIRED.")

    async def dispose_async(self):
        """Simula a liberação determinística assíncrona do recurso."""
        await asyncio.sleep(0.0001) # Simula I/O de liberação
        if self.is_acquired:
            self.is_acquired = False
            print(f"Resource {self.resource_id} DISPOSED successfully.")
            return True
        return False

    # Implementação de IAsyncDisposable (simulada)
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # Garante que dispose_async é chamado, mesmo se ocorrer exceção
        return await self.dispose_async()

async def run_async_lifecycle_test(iterations=1000):
    """Executa o teste de ciclo de vida determinístico assíncrono."""
    print("\n--- Início do Teste Assíncrono ---")
    resources_acquired_count = 0
    resources_disposed_count = 0
    
    tasks = []
    for i in range(1, iterations + 1):
        # Uso do bloco 'async with' garante a chamada determinística de __aexit__ (Dispose)
        async def run_single_cycle(i):
            nonlocal resources_acquired_count, resources_disposed_count
            async with AsyncDeterministicResource(i) as resource:
                resources_acquired_count += 1
                # Simula trabalho assíncrono
                await asyncio.sleep(0.0001)
            
            # Verifica se o dispose foi chamado pelo __aexit__
            if not resource.is_acquired:
                 resources_disposed_count += 1

        tasks.append(run_single_cycle(i))

    # Executa todas as 1000 iterações concorrentemente
    await asyncio.gather(*tasks)

    print("\n--- Teste Concluído ---")
    print(f"Total de iterações: {iterations}")
    print(f"Recursos adquiridos: {resources_acquired_count}")
    print(f"Recursos liberados (Disposed): {resources_disposed_count}")
    
    # Critério de sucesso: 0% de vazamento (Adquiridos == Liberados)
    if resources_acquired_count == resources_disposed_count and resources_acquired_count == iterations:
        print("✅ SUCESSO: Taxa de vazamento de recursos é 0% (Assíncrono).")
        return 0
    else:
        print("❌ FALHA: Vazamento detectado.")
        return 1

if __name__ == "__main__":
    # Execução correta do script Python, não pytest
    exit_code = asyncio.run(run_async_lifecycle_test(1000))
    exit(exit_code)