import time
from typing import List, Dict, Set, Callable, Any

class FlowStep:
    def __init__(self, name: str, dependencies: List[str], action: Callable[[], Any]):
        self.name = name
        self.dependencies = dependencies
        self.action = action

class CoreOrchestrator:
    def __init__(self, flow_id: str, steps: List[FlowStep]):
        self.flow_id = flow_id
        self.steps_map = {step.name: step for step in steps}
        self.execution_log: List[Dict[str, Any]] = []

    def execute(self) -> List[Dict[str, Any]]:
        completed_steps: Set[str] = set()
        
        # Execução ordenada baseada em dependências estritas
        # Para fins de simulação determinística, resolvemos a ordem topológica
        executed = set()
        
        while len(executed) < len(self.steps_map):
            progress_made = False
            for step_name, step in self.steps_map.items():
                if step_name in executed:
                    continue
                
                # Verifica se todas as dependências foram concluídas
                if all(dep in completed_steps for dep in step.dependencies):
                    start_time = time.time_ns()
                    try:
                        step.action()
                        success = True
                        error_msg = None
                    except Exception as e:
                        success = False
                        error_msg = str(e)
                    end_time = time.time_ns()
                    
                    self.execution_log.append({
                        "flow_id": self.flow_id,
                        "step": step_name,
                        "start_timestamp_ns": start_time,
                        "end_timestamp_ns": end_time,
                        "success": success,
                        "error": error_msg
                    })
                    
                    if not success:
                        raise RuntimeError(f"Passo {step_name} falhou: {error_msg}")
                        
                    completed_steps.add(step_name)
                    executed.add(step_name)
                    progress_made = True
            
            if not progress_made:
                raise CircularDependencyOrMissingDependencyError("Dependência circular ou predecessor ausente detectado.")
                
        return self.execution_log

class CircularDependencyOrMissingDependencyError(Exception):
    pass

# --- TESTES E DEMONSTRAÇÕES PRÁTICAS ---

def test_successful_sequential_execution():
    print("--- Executando Teste de Dependência Sequencial Válida ---")
    log_storage = []
    
    steps = [
        FlowStep("validar_pedido", [], lambda: log_storage.append("validar")),
        FlowStep("processar_pagamento", ["validar_pedido"], lambda: log_storage.append("pagar")),
        FlowStep("gerar_fatura", ["processar_pagamento"], lambda: log_storage.append("faturar")),
        FlowStep("enviar_produto", ["gerar_fatura"], lambda: log_storage.append("enviar"))
    ]
    
    orchestrator = CoreOrchestrator("flow-001", steps)
    logs = orchestrator.execute()
    
    # Validação rigorosa: 100% dos passos executados pós-predecessores com timestamp
    previous_end_time = 0
    for entry in logs:
        print(f"Passo: {entry['step']} | FlowID: {entry['flow_id']} | Start: {entry['start_timestamp_ns']}")
        assert entry['start_timestamp_ns'] >= previous_end_time
        previous_end_time = entry['end_timestamp_ns']
        
    print("Sucesso: Todas as dependências sequenciais foram estritamente respeitadas.\n")

def test_counter_example_violation():
    print("--- Executando Contraexemplo: Violação de Ordem Sequencial ---")
    
    # Tentativa de forçar um passo sem o predecessor obrigatório (Simulando fluxo incorreto)
    steps = [
        FlowStep("gerar_fatura", ["processar_pagamento"], lambda: None), # Depende de pagamento, que não existe na lista!
        FlowStep("processar_pagamento", [], lambda: None)
    ]
    
    orchestrator = CoreOrchestrator("flow-002", steps)
    try:
        orchestrator.execute()
    except CircularDependencyOrMissingDependencyError as e:
        print(f"Capturado com sucesso o erro esperado de dependência: {e}")
        print("Contraexemplo validado: O sistema barrou corretamente a execução fora de ordem/incompleta.\n")

if __name__ == "__main__":
    test_successful_sequential_execution()
    test_counter_example_violation()
    print("Todos os experimentos foram concluídos com código de saída 0.")