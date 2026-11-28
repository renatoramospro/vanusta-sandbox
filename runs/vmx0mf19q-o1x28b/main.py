import weakref
import uuid
from typing import Dict, Any, Type, Callable

# --- Definições de Escopo ---
class Scope:
    SINGLETON = "singleton"
    TRANSIENT = "transient"
    REQUEST = "request"
    SESSION = "session"

# --- Dependência de Teste ---
class Service:
    def __init__(self, name: str):
        self.name = name
        # Atributo para verificar identidade
        self.id = id(self)
        print(f"Service '{self.name}' created with ID: {self.id}")

    def __del__(self):
        # Simulação de limpeza (embora GC seja o real mecanismo)
        print(f"Service '{self.name}' destroyed (ID: {self.id})")

# --- Container de DI ---
class DependencyContainer:
    def __init__(self):
        # CORREÇÃO OBRIGATÓRIA: Inicializar todos os atributos de estado
        self._registrations: Dict[Type, Dict[str, Any]] = {}
        # Registros globais (Singleton)
        self.singletons: Dict[Type, Any] = {}
        # Contextos dinâmicos (Request/Session)
        self.request_contexts: Dict[str, Dict[Type, Any]] = {}
        self.session_contexts: Dict[str, Dict[Type, Any]] = {}

    def register(self, service_type: Type[Service], scope: str, factory: Callable[[], Service]):
        # Armazenar registro para referência futura
        self._registrations[service_type] = {'scope': scope, 'factory': factory}
        
    def _get_registration(self, service_type: Type[Service]):
        # Helper para obter o registro
        return self._registrations.get(service_type)

    def get_instance(self, service_type: Type[Service], request_id: str = None, session_id: str = None) -> Service:
        registration = self._get_registration(service_type)
        if not registration:
            raise ValueError(f"Service {service_type.__name__} not registered.")
        
        scope = registration['scope']
        factory = registration['factory']

        # 1. Singleton: Acesso global, sem contexto
        if scope == Scope.SINGLETON:
            if service_type not in self.singletons:
                self.singletons[service_type] = factory()
            return self.singletons[service_type]
        
        # 2. Transient: Cria nova instância sempre
        elif scope == Scope.TRANSIENT:
            return factory()

        # 3. Request/Session: Requer contexto
        elif scope in [Scope.REQUEST, Scope.SESSION]:
            if request_id is None and scope == Scope.REQUEST:
                raise ValueError("Contexto (request_id) ausente para escopo Request.")
            if session_id is None and scope == Scope.SESSION:
                raise ValueError("Contexto (session_id) ausente para escopo Session.")

            # Determinar contexto
            context_id = request_id if scope == Scope.REQUEST else session_id
            
            # Inicializar contexto se necessário
            if context_id not in self.request_contexts and scope == Scope.REQUEST:
                self.request_contexts[context_id] = {}
            elif context_id not in self.session_contexts and scope == Scope.SESSION:
                self.session_contexts[context_id] = {}

            context = self.request_contexts.get(context_id) if scope == Scope.REQUEST else self.session_contexts.get(context_id)

            if not context:
                 # Isso deve ser tratado pelos checks acima, mas é uma segurança
                 raise RuntimeError("Contexto não inicializado corretamente.")

            # Verificar se já existe no contexto
            if service_type not in context:
                instance = factory()
                context[service_type] = instance
            return context[service_type]

        raise NotImplementedError(f"Scope {scope} não suportado.")

    def end_request(self, request_id: str):
        if request_id in self.request_contexts:
            # Limpar referências do contexto
            for service_type, instance in self.request_contexts[request_id].items():
                # Remover a referência do container
                del self.request_contexts[request_id][service_type]
            # Remover o contexto inteiro se estiver vazio
            if not self.request_contexts[request_id]:
                del self.request_contexts[request_id]
            print(f"--- Request {request_id} finalizado e contexto limpo. ---")

    def end_session(self, session_id: str):
        if session_id in self.session_contexts:
            # Limpar referências do contexto
            for service_type, instance in self.session_contexts[session_id].items():
                # Remover a referência do container
                del self.session_contexts[session_id][service_type]
            # Remover o contexto inteiro se estiver vazio
            if not self.session_contexts[session_id]:
                del self.session_contexts[session_id]
            print(f"--- Session {session_id} finalizada e contexto limpo. ---")


# --- Teste ---
def run_test():
    container = DependencyContainer()
    
    # Setup de serviços
    Service = Service # Usando a classe Service como Type
    
    # Registro: Singleton (Global)
    container.register(Service, Scope.SINGLETON, lambda: Service("GlobalService"))
    
    # Registro: Transient (Novo a cada chamada)
    container.register(Service, Scope.TRANSIENT, lambda: Service("TransientService"))
    
    # Setup de Contextos de Teste
    req1_id = str(uuid.uuid4())
    req2_id = str(uuid.uuid4())
    sess_id = str(uuid.uuid4())

    print("\n=====================================================")
    print("TESTE 1: Singleton (Deve ser o mesmo objeto sempre)")
    s1_a = container.get_instance(Service, request_id=req1_id)
    s1_b = container.get_instance(Service, request_id=req2_id)
    assert s1_a.id == s1_b.id
    print(f"✅ Singleton OK (Reutilização): IDs {s1_a.id} são iguais.")

    print("\n=====================================================")
    print("TESTE 2: Transient (Deve ser diferente sempre)")
    t1_a = container.get_instance(Service, request_id=req1_id)
    t1_b = container.get_instance(Service, request_id=req1_id)
    assert t1_a.id != t1_b.id
    print(f"✅ Transient OK (Novidade): IDs {t1_a.id} e {t1_b.id} são diferentes.")

    print("\n=====================================================")
    print("TESTE 3: Request (Isolamento entre requisições)")
    # Deve ser diferente de s1_a (Singleton)
    r1_a = container.get_instance(Service, request_id=req1_id)
    assert r1_a.id != s1_a.id
    # Deve ser diferente de r2_a
    r2_a = container.get_instance(Service, request_id=req2_id)
    assert r1_a.id != r2_a.id
    print(f"✅ Request OK (Isolamento): IDs {r1_a.id} e {r2_a.id} são diferentes.")

    print("\n=====================================================")
    print("TESTE 4: Session (Reutilização em requisições diferentes da mesma sessão)")
    # Deve ser o mesmo em req1 e req2, mas diferente de Request
    se1_a = container.get_instance(Service, request_id=req1_id, session_id=sess_id)
    se1_b = container.get_instance(Service, request_id=req2_id, session_id=sess_id)
    assert se1_a.id == se1_b.id
    print(f"✅ Session OK (Reutilização): IDs {se1_a.id} são iguais em Req 1 e Req 2 dentro da Sessão.")

    # --- Teste de Descarte (Vazamento de Memória) ---
    print("\n=====================================================")
    print("TESTE 5: Descarte (Simulação de fim de ciclo)")
    
    # 5a. Fim da Requisição 1
    container.end_request(req1_id)
    
    # 5b. Fim da Sessão
    container.end_session(sess_id)
    
    # 5c. Fim da Requisição 2
    container.end_request(req2_id)

    # Verificação de limpeza do container
    assert not container.request_contexts
    assert not container.session_contexts
    print("✅ Descarte OK: Contextos de Request e Session foram removidos do container.")
    print("\n--- Teste concluído com sucesso. ---")


if __name__ == "__main__":
    run_test()