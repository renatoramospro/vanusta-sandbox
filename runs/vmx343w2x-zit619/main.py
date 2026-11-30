import time
from abc import ABC, abstractmethod
from typing import Dict, Any

# --- 1. Contrato de Componente ---
class IComponent(ABC):
    """Interface que todos os plugins devem implementar."""
    @abstractmethod
    def process(self, data: Any) -> Any:
        pass

# --- 2. Implementações de Plugins (Modelos) ---
class PreprocessorA(IComponent):
    def process(self, data: Any) -> Any:
        # Simula pré-processamento rápido
        time.sleep(0.01) 
        return {"input": data, "processed": True}

class PreprocessorB(IComponent):
    def process(self, data: Any) -> Any:
        # Simula pré-processamento ligeiramente mais lento
        time.sleep(0.02) 
        return {"input": data, "processed": True, "version": "B"}

class InferenceEngineX(IComponent):
    def process(self, data: Any) -> Any:
        # Simula inferência
        time.sleep(0.05)
        return {"inference_result": f"Result for {data['input']}"}

# --- 3. Plugin Manager (Orquestrador) ---
class PluginManager:
    """Gerencia e executa os plugins dinamicamente."""
    def __init__(self):
        # Simula o registro dinâmico via configuração/serviço de descoberta
        self.plugins: Dict[str, IComponent] = {}

    def register_plugin(self, name: str, component: IComponent):
        """Adiciona ou substitui um plugin em tempo de execução."""
        print(f"[MANAGER] Registrando/Substituindo {name} com {type(component).__name__}")
        self.plugins[name] = component

    def execute_pipeline(self, initial_data: Any) -> Any:
        """Executa a cadeia de componentes configurados."""
        if 'preprocessor' not in self.plugins or 'inference' not in self.plugins:
            raise ValueError("Pipeline incompleto: preprocessor ou inference ausente.")
        
        # Fluxo de execução: Preprocessor -> Inference
        data = self.plugins['preprocessor'].process(initial_data)
        final_result = self.plugins['inference'].process(data)
        return final_result

# --- 4. Demonstração de Intercambialidade (Hot-Swap) ---
def run_demonstration():
    manager = PluginManager()
    
    # --- Fase 1: Configuração Inicial (A) ---
    manager.register_plugin('preprocessor', PreprocessorA())
    manager.register_plugin('inference', InferenceEngineX())
    
    print("\n--- Executando com PreprocessorA ---")
    start_time = time.time()
    result_a = manager.execute_pipeline("test_data_1")
    duration_a = time.time() - start_time
    print(f"Resultado A: {result_a}")
    print(f"Tempo de execução A: {duration_a:.3f}s")

    # --- Fase 2: Troca de Componente em Tempo de Execução (Hot-Swap) ---
    # A troca é feita apenas alterando o registro do Manager, sem modificar o código do execute_pipeline.
    print("\n*** REALIZANDO HOT-SWAP: A -> B ***")
    manager.register_plugin('preprocessor', PreprocessorB())
    
    # --- Fase 3: Execução com Novo Componente (B) ---
    print("\n--- Executando com PreprocessorB ---")
    start_time = time.time()
    result_b = manager.execute_pipeline("test_data_2")
    duration_b = time.time() - start_time
    print(f"Resultado B: {result_b}")
    print(f"Tempo de execução B: {duration_b:.3f}s")

    # Validação: O orquestrador (execute_pipeline) não foi alterado entre Fase 1 e Fase 3.
    assert result_b['version'] == 'B'
    print("\n[VALIDACAO] Sucesso: O orquestrador funcionou corretamente após a troca de componente sem alteração de código.")

if __name__ == "__main__":
    run_demonstration()