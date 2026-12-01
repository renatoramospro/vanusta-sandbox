import time
import threading
import logging
from datetime import datetime

# Configuração de logging estruturado
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class FlowConfig:
    """Gerencia o estado de configuração de forma thread-safe."""
    def __init__(self, initial_timeout=1000):
        self._timeout = initial_timeout
        self._lock = threading.Lock()
        self.log_prefix = "ConfigService"

    def get_timeout(self):
        """Retorna o timeout atual de forma thread-safe."""
        with self._lock:
            return self._timeout

    def update_timeout(self, new_timeout: int) -> bool:
        """Atualiza o timeout de forma atômica e registra o log de sucesso."""
        with self._lock:
            if new_timeout <= 0:
                logging.error(f"{self.log_prefix}: Timeout inválido fornecido: {new_timeout}")
                return False
            
            old_timeout = self._timeout
            self._timeout = new_timeout
            
            # Validação do critério de sucesso: log contendo a mensagem esperada
            log_message = f"Timeout updated to {new_timeout} ms"
            logging.info(f"{self.log_prefix}: {log_message}")
            return True

def workflow_instance(config: FlowConfig, instance_id: int):
    """Simula uma instância de fluxo de trabalho que usa a configuração."""
    # Simula o trabalho que depende do timeout
    current_timeout = config.get_timeout()
    # Simula a execução do fluxo
    time.sleep(0.1) # Pequeno delay para permitir concorrência
    print(f"Instance {instance_id} running with timeout: {current_timeout} ms")
    return current_timeout

def test_dynamic_config_update():
    """Executa o teste de latência de propagação."""
    config = FlowConfig(initial_timeout=1000)
    
    # 1. Inicializa instâncias de fluxo (que leem o timeout inicial)
    threads = []
    for i in range(3):
        t = threading.Thread(target=workflow_instance, args=(config, i + 1))
        threads.append(t)
        t.start()
    
    # Espera um pouco para garantir que as instâncias leram o valor inicial
    time.sleep(0.3) 
    
    # 2. Dispara a alteração via endpoint simulado
    new_timeout = 500
    start_time = time.time()
    success = config.update_timeout(new_timeout)
    end_time_update = time.time()
    
    if not success:
        print("Teste falhou: Atualização de timeout não foi bem-sucedida.")
        return

    # 3. Dispara novas instâncias para verificar a propagação
    threads_new = []
    for i in range(3, 6):
        t = threading.Thread(target=workflow_instance, args=(config, i + 1))
        threads_new.append(t)
        t.start()

    # Espera todas as threads terminarem
    for t in threads:
        t.join()
    for t in threads_new:
        t.join()

    end_time_propagation = time.time()
    
    # 4. Validação de Critério de Sucesso
    latency = end_time_propagation - start_time
    
    print("\n--- RESULTADO DO TESTE ---")
    print(f"Tempo total desde início da atualização até conclusão das novas instâncias: {latency:.3f} segundos")
    
    # Critério: Alteração refletida em menos de 5s
    if latency < 5.0:
        print("✅ SUCESSO: Latência de propagação é menor que 5 segundos.")
    else:
        print("❌ FALHA: Latência de propagação é maior ou igual a 5 segundos.")

if __name__ == "__main__":
    test_dynamic_config_update()