import time
import contextlib

# Simulação de um recurso que precisa de liberação determinística (ex: socket, handle)
class DeterministicResource:
    def __init__(self, resource_id):
        self.resource_id = resource_id
        self.is_acquired = True
        print(f"Resource {self.resource_id} ACQUIRED.")

    def dispose(self):
        """Simula a liberação determinística do recurso."""
        if self.is_acquired:
            self.is_acquired = False
            print(f"Resource {self.resource_id} DISPOSED successfully.")
            return True
        return False

    # Implementação de IDisposable (simulada)
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Garante que dispose() é chamado, mesmo se ocorrer exceção
        return self.dispose()

def run_lifecycle_test(iterations=1000):
    """Executa o teste de ciclo de vida determinístico."""
    print("\n--- Iniciando Teste de Ciclo de Vida (1000 iterações) ---")
    
    # Contador para verificar se todos os recursos foram liberados
    resources_acquired_count = 0
    resources_disposed_count = 0
    
    for i in range(1, iterations + 1):
        # Uso do bloco 'with' garante a chamada determinística de __exit__ (Dispose)
        with DeterministicResource(i) as resource:
            resources_acquired_count += 1
            # Simula trabalho
            time.sleep(0.0001)
        
        # A liberação ocorre imediatamente ao sair do 'with'
        # Nota: Em Python, o __exit__ já chama o dispose internamente, 
        # mas mantemos a lógica de contagem para validação explícita do critério.
        if not resource.is_acquired: # Verifica se o dispose foi chamado pelo __exit__
             resources_disposed_count += 1

    print("\n--- Teste Concluído ---")
    print(f"Total de iterações: {iterations}")
    print(f"Recursos adquiridos: {resources_acquired_count}")
    print(f"Recursos liberados (Disposed): {resources_disposed_count}")
    
    # Critério de sucesso: 0% de vazamento (Adquiridos == Liberados)
    if resources_acquired_count == resources_disposed_count and resources_acquired_count == iterations:
        print("✅ SUCESSO: Taxa de vazamento de recursos é 0%.")
        return 0
    else:
        print("❌ FALHA: Vazamento detectado.")
        return 1

if __name__ == "__main__":
    exit_code = run_lifecycle_test(1000)
    exit(exit_code)