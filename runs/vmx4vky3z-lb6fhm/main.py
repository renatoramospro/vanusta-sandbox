import os
from typing import Protocol, Dict, Type

# 1. Definição da Interface
class IService(Protocol):
    """Interface que todos os serviços devem implementar."""
    def execute(self) -> str:
        ...

# 2. Implementações Concretas
class MockService:
    """Implementação de teste/mock."""
    def execute(self) -> str:
        return "Executando MockService: Dependência injetada via MOCK."

class RealService:
    """Implementação de produção."""
    def execute(self) -> str:
        return "Executando RealService: Dependência injetada via REAL."

# Simulação de um Container de DI simples
class DependencyContainer:
    def __init__(self):
        self._services: Dict[str, IService] = {}

    def register(self, name: str, service: IService):
        self._services[name] = service

    def resolve(self, name: str) -> IService:
        if name not in self._services:
            raise ValueError(f"Serviço {name} não registrado.")
        return self._services[name]

# 3. Helper de Configuração Condicional
def configure_dependencies(container: DependencyContainer):
    """
    Lê SERVICE_PROVIDER e registra o provedor apropriado no container.
    Não altera o código de bootstrap, apenas o preenchimento do container.
    """
    provider = os.environ.get("SERVICE_PROVIDER", "REAL") # Default para REAL
    
    if provider == "MOCK":
        print("INFO: Configurando provedor como MOCK.")
        container.register("service", MockService())
    elif provider == "REAL":
        print("INFO: Configurando provedor como REAL (default).")
        container.register("service", RealService())
    else:
        # Garante que qualquer outro valor falhe explicitamente, atendendo à cobertura limitada
        raise ValueError(f"Provedor de serviço desconhecido: {provider}. Deve ser MOCK ou REAL.")

# 4. Experimento de Teste
def run_test(env_setting: str, expected_substring: str):
    """Executa o teste para uma configuração de ambiente específica."""
    # 1. Isolamento do ambiente: Salva e limpa a variável de ambiente
    original_env = os.environ.get("SERVICE_PROVIDER")
    os.environ["SERVICE_PROVIDER"] = env_setting
    
    try:
        # 2. Inicialização e Configuração
        container = DependencyContainer()
        configure_dependencies(container)
        
        # 3. Resolução e Verificação
        service = container.resolve("service")
        result = service.execute()
        
        # 4. Observável: Assert e impressão
        assert expected_substring in result, f"Falha: Esperado '{expected_substring}' mas obteve '{result}'"
        print(f"✅ TESTE SUCESSO ({env_setting}): {result}")
        
    except Exception as e:
        print(f"❌ TESTE FALHA ({env_setting}): {e}")
    finally:
        # 5. Limpeza: Restaura o ambiente original
        if original_env is None:
            if "SERVICE_PROVIDER" in os.environ:
                del os.environ["SERVICE_PROVIDER"]
        else:
            os.environ["SERVICE_PROVIDER"] = original_env

if __name__ == "__main__":
    print("--- Iniciando Teste de Injeção de Dependência Configurável ---")
    
    # Teste 1: MOCK (Critério de Sucesso Principal)
    run_test("MOCK", "MockService")
    
    # Teste 2: REAL (Cobertura Adicional)
    run_test("REAL", "RealService")
    
    # Teste 3: Omissão (Deve cair no default REAL)
    # Para simular omissão, removemos a variável temporariamente
    original_env = os.environ.pop("SERVICE_PROVIDER", None)
    run_test("", "RealService") # Passando string vazia simula ausência de definição
    if original_env:
        os.environ["SERVICE_PROVIDER"] = original_env
        
    # Ataque de Propósito: Teste de falha (Provedor desconhecido)
    print("\n--- Teste de Contraexemplo (Provedor Inválido) ---")
    original_env = os.environ.pop("SERVICE_PROVIDER", None)
    try:
        os.environ["SERVICE_PROVIDER"] = "INVALID_PROVIDER"
        container = DependencyContainer()
        configure_dependencies(container)
    except ValueError as e:
        print(f"✅ CONTRAEXEMPLO SUCESSO: Capturou erro esperado: {e}")
    finally:
        if original_env is None:
            if "SERVICE_PROVIDER" in os.environ:
                del os.environ["SERVICE_PROVIDER"]
        else:
            os.environ["SERVICE_PROVIDER"] = original_env
    
    print("\n--- Testes Concluídos ---")