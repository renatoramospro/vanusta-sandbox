import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Type, List
import copy

# --- 1. Contrato de Componente (Refinado com Contexto) ---
class IComponent(ABC):
    """Interface que todos os plugins devem implementar. Retorna resultado e contexto de linhagem."""
    @abstractmethod
    def process(self, data: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        """Retorna um dicionário contendo 'result' e o 'context' atualizado."""
        pass

# --- 2. Implementações de Plugins (Modelos) ---
class PreprocessorA(IComponent):
    def process(self, data: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        time.sleep(0.01) 
        # Atualiza o contexto com sua versão
        context['preprocessor_version'] = 'A'
        return {"result": f"A_processed({data})", "context": context}

class PreprocessorB(IComponent):
    def process(self, data: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        time.sleep(0.01) 
        context['preprocessor_version'] = 'B'
        return {"result": f"B_processed({data})", "context": context}

class InferenceEngineX(IComponent):
    def process(self, data: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        time.sleep(0.02) # Simula inferência
        context['inference_version'] = 'X'
        return {"result": f"Result for {data}", "context": context}

class PostprocessorZ(IComponent):
    def process(self, data: Any, context: Dict[str, Any]) -> Dict[str, Any]:
        time.sleep(0.005)
        # Consolida o resultado final e mantém o contexto de linhagem
        final_output = f"Finalized({data['result']})"
        return {"result": final_output, "context": context}

# --- 3. Plugin Manager (Orquestrador) ---
class PluginManager:
    def __init__(self):
        # Armazena instâncias de componentes
        self.plugins: Dict[str, IComponent] = {}
        # Snapshot atômico para garantir consistência durante a troca
        self._active_pipeline_snapshot: Dict[str, IComponent] = {}

    def register_plugin(self, name: str, component: IComponent):
        """Registra ou substitui um componente em tempo de execução."""
        if name in self.plugins:
            print(f"[MANAGER] Substituindo {name} com {component.__class__.__name__}")
        else:
            print(f"[MANAGER] Registrando {name} com {component.__class__.__name__}")
        self.plugins[name] = component

    def _update_snapshot(self):
        """Cria um snapshot atômico do pipeline ativo."""
        self._active_pipeline_snapshot = copy.deepcopy(self.plugins)
        print("[MANAGER] Snapshot do pipeline atualizado atomicamente.")

    def execute_pipeline(self, data: Any) -> Dict[str, Any]:
        """Executa o pipeline usando o snapshot ativo para garantir consistência."""
        
        # Usa o snapshot para evitar leituras inconsistentes durante um hot-swap
        pipeline_to_use = self._active_pipeline_snapshot
        
        pipeline_order = ['preprocessor', 'inference', 'postprocessor']
        
        # Inicializa o contexto de linhagem
        initial_context = {} 
        current_data = {"input": data, "context": initial_context}
        
        for name in pipeline_order:
            if name not in pipeline_to_use:
                raise RuntimeError(f"Componente '{name}' não registrado no pipeline ativo.")
            
            component = pipeline_to_use[name]
            # Passa o contexto atualizado para a próxima etapa
            execution_output = component.process(current_data, current_data['context'])
            
            # Atualiza o estado para a próxima iteração
            current_data = execution_output
            
        # Retorna o resultado final e o contexto completo
        return {"final_output": current_data['result'], "context": current_data['context']}

# --- Demonstração ---
def run_demonstration():
    manager = PluginManager()
    
    # --- Fase 1: Configuração Inicial (A) ---
    manager.register_plugin('preprocessor', PreprocessorA())
    manager.register_plugin('inference', InferenceEngineX())
    manager.register_plugin('postprocessor', PostprocessorZ())
    manager._update_snapshot() # Primeiro snapshot
    
    print("\n--- Executando com PreprocessorA ---")
    start_time = time.time()
    result_a = manager.execute_pipeline("test_data_1")
    duration_a = time.time() - start_time
    print(f"Resultado A: {result_a}")
    print(f"Tempo de execução A: {duration_a:.3f}s")

    # --- Fase 2: Troca de Componente em Tempo de Execução (Hot-Swap) ---
    print("\n*** REALIZANDO HOT-SWAP: A -> B ***")
    # 1. Atualiza o registro (o que é visível para novos registros)
    manager.register_plugin('preprocessor', PreprocessorB())
    # 2. Atualiza o snapshot ATOMICAMENTE, garantindo que requisições em andamento não sejam afetadas
    manager._update_snapshot() 
    
    # --- Fase 3: Execução com Novo Componente (B) ---
    print("\n--- Executando com PreprocessorB ---")
    start_time = time.time()
    result_b = manager.execute_pipeline("test_data_2")
    duration_b = time.time() - start_time
    print(f"Resultado B: {result_b}")
    print(f"Tempo de execução B: {duration_b:.3f}s")

    # Validação: O contexto deve refletir B, e o resultado final deve ser consistente.
    # O assert agora testa a linhagem correta, não apenas a versão do preprocessor.
    assert result_b['context']['preprocessor_version'] == 'B'
    assert result_b['context']['inference_version'] == 'X' # Inferência não mudou
    assert result_b['context']['postprocessor_version'] == 'Z'
    print("\n[VALIDACAO] Sucesso: O orquestrador funcionou corretamente após a troca de componente sem alteração de código e mantendo a linhagem de versão.")

if __name__ == "__main__":
    run_demonstration()