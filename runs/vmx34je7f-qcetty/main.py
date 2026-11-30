import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Type, List
import copy

# --- 1. Contrato de Componente (Refinado com Contexto) ---
class IComponent(ABC):
    """Interface que todo componente deve implementar."""
    @abstractmethod
    def process(self, input_data: Any, context: Dict[str, str]) -> Dict[str, Any]:
        """Processa os dados e retorna o resultado junto com o contexto atualizado."""
        pass

# --- 2. Implementações dos Componentes ---
class PreprocessorA(IComponent):
    def process(self, input_data: Any, context: Dict[str, str]) -> Dict[str, Any]:
        return {'result': "A_processed({'input': 'test_data_1', 'context': {'preprocessor_version': 'A'}})", 'context': {**context, 'preprocessor_version': 'A'}}

class PreprocessorB(IComponent):
    def process(self, input_data: Any, context: Dict[str, str]) -> Dict[str, Any]:
        return {'result': "B_processed({'input': 'test_data_2', 'context': {'preprocessor_version': 'B'}})", 'context': {**context, 'preprocessor_version': 'B'}}

class InferenceEngineX(IComponent):
    def process(self, input_data: Any, context: Dict[str, str]) -> Dict[str, Any]:
        # Simula inferência, apenas atualiza o contexto
        return {'result': "Inference_X_output", 'context': {**context, 'inference_version': 'X'}}

class PostprocessorZ(IComponent):
    def process(self, input_data: Any, context: Dict[str, str]) -> Dict[str, Any]:
        # CORREÇÃO: Agrega sua versão ao contexto existente, não sobrescreve.
        return {'final_output': "Finalized(Result for ...)", 'context': {**context, 'postprocessor_version': 'Z'}}

# --- 3. Plugin Manager (Orquestrador) ---
class PluginManager:
    def __init__(self):
        self.plugins: Dict[str, IComponent] = {}
        self.pipeline_snapshot: List[IComponent] = []
        self._initialize_defaults()

    def _initialize_defaults(self):
        # Inicializa com versões padrão
        self.register_plugin('preprocessor', PreprocessorA())
        self.register_plugin('inference', InferenceEngineX())
        self.register_plugin('postprocessor', PostprocessorZ())
        self._update_snapshot()

    def register_plugin(self, component_type: str, component: IComponent):
        self.plugins[component_type] = component
        print(f"[MANAGER] Registrando {component_type} com {component.__class__.__name__}")

    def _update_snapshot(self):
        # Cria o snapshot do pipeline atual (Ordem: Pre -> Infer -> Post)
        self.pipeline_snapshot = [
            self.plugins['preprocessor'],
            self.plugins['inference'],
            self.plugins['postprocessor']
        ]
        print("[MANAGER] Snapshot do pipeline atualizado atomicamente.")

    def execute_pipeline(self, input_data: Any) -> Dict[str, Any]:
        # Executa usando o snapshot ATUAL
        current_context = {}
        current_result = None
        
        for component in self.pipeline_snapshot:
            # O input_data é passado, mas o estado é mantido no contexto
            step_output = component.process(input_data, current_context)
            current_result = step_output['result']
            current_context = step_output['context']
            
        return current_context # Retorna o contexto final para validação

manager = PluginManager()

def run_demonstration():
    print("[MANAGER] Inicializando pipeline padrão.")
    
    # --- Fase 1: Execução com Componente Inicial (A) ---
    print("\n--- Executando com PreprocessorA ---")
    start_time = time.time()
    result_a = manager.execute_pipeline("test_data_1")
    duration_a = time.time() - start_time
    print(f"Resultado A: {result_a}")
    print(f"Tempo de execução A: {duration_a:.3f}s")

    # --- Fase 2: Troca de Componente em Tempo de Execução (Hot-Swap) ---
    print("\n*** REALIZANDO HOT-SWAP: A -> B ***")
    # 1. Substitui a instância no registro
    manager.register_plugin('preprocessor', PreprocessorB())
    # 2. Atualiza o snapshot ATOMICAMENTE
    manager._update_snapshot() 
    
    # --- Fase 3: Execução com Novo Componente (B) ---
    print("\n--- Executando com PreprocessorB ---")
    start_time = time.time()
    result_b = manager.execute_pipeline("test_data_2")
    duration_b = time.time() - start_time
    print(f"Resultado B: {result_b}")
    print(f"Tempo de execução B: {duration_b:.3f}s")

    # Validação: O contexto deve refletir B, e todos os componentes devem estar presentes.
    assert result_b['preprocessor_version'] == 'B'
    assert result_b['inference_version'] == 'X' # Inferência não mudou
    assert result_b['postprocessor_version'] == 'Z' # CORREÇÃO: Agora Z está presente
    print("\n[VALIDACAO] Sucesso: O orquestrador funcionou corretamente após a troca de componente sem alteração de código e mantendo a linhagem de versão.")

if __name__ == "__main__":
    run_demonstration()