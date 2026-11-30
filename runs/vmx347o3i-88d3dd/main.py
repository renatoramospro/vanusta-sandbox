import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Type
import inspect

# --- 1. Contrato de Componente (Refinado) ---
class IComponent(ABC):
    """Interface que todos os plugins devem implementar. Deve garantir um contrato de saída padronizado."""
    @abstractmethod
    def process(self, data: Any) -> Dict[str, Any]:
        """Retorna um dicionário padronizado contendo 'version' e o resultado."""
        pass

# --- 2. Implementações de Plugins (Modelos) ---
class PreprocessorA(IComponent):
    def process(self, data: Any) -> Dict[str, Any]:
        time.sleep(0.01) 
        return {"input": data, "processed_data": "A_processed"}

class PreprocessorB(IComponent):
    def process(self, data: Any) -> Dict[str, Any]:
        time.sleep(0.01) 
        # CORREÇÃO: Adiciona 'version' conforme exigido pelo contrato revisado
        return {"input": data, "processed_data": "B_processed", "version": "B"}

class InferenceEngineX(IComponent):
    def process(self, data: Any) -> Dict[str, Any]:
        time.sleep(0.02) # Simula inferência
        return {"inference_result": f"Result for {data}"}

class PostprocessorZ(IComponent):
    def process(self, data: Any) -> Dict[str, Any]:
        time.sleep(0.005)
        # Simula pós-processamento e garante o contrato
        return {"final_output": f"Finalized({data['inference_result']})", "version": "Z"}

# --- 3. Plugin Manager (Orquestrador) ---
class PluginManager:
    def __init__(self):
        # Armazena instâncias de componentes
        self.plugins: Dict[str, IComponent] = {}
        # Armazena tipos para referência, mas o orquestrador usa a instância
        self.plugin_types: Dict[str, Type[IComponent]] = {}

    def register_plugin(self, name: str, component: IComponent):
        """Registra ou substitui um componente em tempo de execução."""
        if name in self.plugins:
            print(f"[MANAGER] Substituindo {name} com {component.__class__.__name__}")
        else:
            print(f"[MANAGER] Registrando {name} com {component.__class__.__name__}")
        self.plugins[name] = component

    def execute_pipeline(self, data: Any) -> Dict[str, Any]:
        """Executa o pipeline na ordem definida: Preprocessor -> Inference -> Postprocessor."""
        
        # Ordem fixa do pipeline (não muda, apenas os componentes mudam)
        pipeline_order = ['preprocessor', 'inference', 'postprocessor']
        
        current_data = data
        
        for name in pipeline_order:
            if name not in self.plugins:
                raise RuntimeError(f"Componente '{name}' não registrado no pipeline.")
            
            component = self.plugins[name]
            # O orquestrador chama o método process() sem saber a implementação concreta
            current_data = component.process(current_data)
            
        return current_data

# --- 4. Demonstração de Intercambialidade (Hot-Swap) ---
def run_demonstration():
    manager = PluginManager()
    
    # --- Fase 1: Configuração Inicial (A) ---
    manager.register_plugin('preprocessor', PreprocessorA())
    manager.register_plugin('inference', InferenceEngineX())
    manager.register_plugin('postprocessor', PostprocessorZ()) # Adicionado Postprocessor
    
    print("\n--- Executando com PreprocessorA ---")
    start_time = time.time()
    result_a = manager.execute_pipeline("test_data_1")
    duration_a = time.time() - start_time
    print(f"Resultado A: {result_a}")
    print(f"Tempo de execução A: {duration_a:.3f}s")

    # --- Fase 2: Troca de Componente em Tempo de Execução (Hot-Swap) ---
    print("\n*** REALIZANDO HOT-SWAP: A -> B ***")
    # A troca é feita apenas alterando o registro do Manager, sem modificar o código do execute_pipeline.
    manager.register_plugin('preprocessor', PreprocessorB())
    
    # --- Fase 3: Execução com Novo Componente (B) ---
    print("\n--- Executando com PreprocessorB ---")
    start_time = time.time()
    result_b = manager.execute_pipeline("test_data_2")
    duration_b = time.time() - start_time
    print(f"Resultado B: {result_b}")
    print(f"Tempo de execução B: {duration_b:.3f}s")

    # Validação: O orquestrador (execute_pipeline) não foi alterado entre Fase 1 e Fase 3.
    # O assert agora testa o contrato de saída padronizado (incluindo 'version')
    assert result_b['version'] == 'B'
    print("\n[VALIDACAO] Sucesso: O orquestrador funcionou corretamente após a troca de componente sem alteração de código.")

if __name__ == "__main__":
    run_demonstration()