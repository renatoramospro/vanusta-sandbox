import time
import json
import random
from typing import Dict, Any, Optional

# --- Simulação de Componentes ---

class ExternalService:
    """Simula um serviço externo que pode falhar."""
    def __init__(self):
        self.should_fail = False

    def set_failure(self, fail: bool):
        self.should_fail = fail

    def call(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if self.should_fail:
            raise ConnectionError("Serviço externo indisponível (Falha Parcial)")
        # Simula processamento bem-sucedido
        return {"service_result": f"Processed_{data['id']}", "timestamp": time.time()}

class CoreFlow:
    """Representa o fluxo Core com mecanismo de recuperação."""
    def __init__(self, service: ExternalService):
        self.service = service
        self.state: Dict[str, Any] = {"id": "T123", "status": "INICIAL", "data_processed": None}
        self.checkpoint: Optional[Dict[str, Any]] = None
        self.is_running = False
        self.start_time = 0.0

    def checkpoint_state(self):
        """Salva um snapshot determinístico do estado."""
        self.checkpoint = self.state.copy()
        print(f"[CHECKPOINT] Estado salvo: {self.state['status']}")

    def restore_state(self, checkpoint: Dict[str, Any]):
        """Restaura o estado a partir de um checkpoint válido."""
        self.state = checkpoint
        print(f"[RECOVERY] Estado restaurado para: {self.state['status']}")

    def run_step(self):
        """Executa uma etapa do fluxo, simulando trabalho."""
        if self.state['status'] == "INICIAL":
            print("-> Etapa 1: Chamando serviço externo...")
            try:
                result = self.service.call(self.state)
                self.state['data_processed'] = result
                self.state['status'] = "PROCESSANDO"
                self.checkpoint_state()
            except ConnectionError as e:
                print(f"[ERROR] Falha detectada: {e}. Iniciando recuperação.")
                # Simula a detecção de falha e o início do processo de recuperação
                return False # Indica falha na etapa atual
        
        elif self.state['status'] == "PROCESSANDO":
            print("-> Etapa 2: Finalizando fluxo...")
            self.state['status'] = "CONCLUIDO"
            self.checkpoint_state()
            print("Fluxo concluído com sucesso.")
            return True

        return True

    def start(self):
        self.is_running = True
        self.start_time = time.time()
        print("--- Fluxo Core Iniciado ---")

    def simulate_failure_and_recover(self, initial_checkpoint: Dict[str, Any]):
        """Simula a falha e executa a recuperação."""
        print("\n--- SIMULAÇÃO DE FALHA E RECUPERAÇÃO ---")
        
        # 1. Simula a falha (o serviço externo falha)
        self.service.set_failure(True)
        
        # 2. Tenta executar a etapa que falhou
        success = self.run_step()
        
        if not success:
            # 3. Inicia a recuperação
            print("Iniciando processo de recuperação determinística...")
            start_recovery_time = time.time()
            
            # 4. Restaura o estado
            self.restore_state(initial_checkpoint)
            
            # 5. Tenta reexecutar a etapa que falhou (agora o serviço está OK)
            self.service.set_failure(False)
            print("Serviço externo restaurado para operação normal.")
            
            # Reexecuta a etapa que falhou (deve ser a Etapa 1 novamente)
            success_after_recovery = self.run_step()
            
            end_recovery_time = time.time()
            recovery_duration = end_recovery_time - start_recovery_time
            
            print(f"\n[RESULTADO] Duração da recuperação: {recovery_duration:.3f} segundos.")
            
            # Critério de Sucesso: Restauração em < 5s
            if recovery_duration < 5.0:
                print("✅ CRITÉRIO DE SUCESSO ATENDIDO: Recuperação em menos de 5 segundos.")
            else:
                print("❌ CRITÉRIO DE SUCESSO FALHOU: Recuperação excedeu 5 segundos.")
            
            return success_after_recovery
        return False

# --- Execução Principal ---
if __name__ == "__main__":
    service = ExternalService()
    flow = CoreFlow(service)
    
    flow.start()
    
    # 1. Executa até o primeiro checkpoint (Estado INICIAL -> PROCESSANDO)
    flow.run_step() 
    
    # Captura o estado *antes* da falha (o checkpoint válido)
    initial_checkpoint = flow.checkpoint
    print(f"\n[INFO] Checkpoint válido capturado antes da falha: {initial_checkpoint}")
    
    # 2. Simula falha e recupera
    flow.simulate_failure_and_recover(initial_checkpoint)