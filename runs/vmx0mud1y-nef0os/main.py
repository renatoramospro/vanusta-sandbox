import weakref
import uuid
from typing import Dict, Any, Type, Callable

# --- Definições de Escopo ---
class Scope:
    SINGLETON = "singleton"
    TRANSIENT = "transient"
    REQUEST = "request"
    SESSION = "session"

# --- Dependência de Teste (Definida no escopo global para acesso em run_test) ---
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
        self._registrations[service_type] = {'scope': scope, 'factory': factory}

    def _get_registration(self, service_type: Type[Service]):
        return self._registrations.get(service_type)

    def get_instance(self, service_type: Type[Service], request_id: str = None, session_id: str = None) -> Service:
        registration = self._get_registration(service_type)
        if not registration:
            raise ValueError(f"Service {service_type.__name__} not registered.")

        scope = registration['scope']
        factory = registration['factory']

        if scope == Scope.SINGLETON:
            if service_type not in self.singletons:
                self.singletons[service_type] = factory()
            return self.singletons[service_type]
        
        elif scope == Scope.TRANSIENT:
            return factory()

        elif scope == Scope.REQUEST:
            if not request_id:
                raise ValueError("Contexto (request_id) ausente para escopo dinâmico.")
            if request_id not in self.request_contexts:
                self.request_contexts[request_id] = {}
            if service_type not in self.request_contexts[request_id]:
                self.request_contexts[request_id][service_type] = factory()
            return self.request_contexts[request_id][service_type]

        elif scope == Scope.SESSION:
            if not session_id:
                raise ValueError("Contexto (session_id) ausente para escopo dinâmico.")
            if session_id not in self.session_contexts:
                self.session_contexts[session_id] = {}
            if service_type not in self.session_contexts[session_id]:
                self.session_contexts[session_id][service_type] = factory()
            return self.session_contexts[session_id][service_type]
        
        else:
            raise ValueError(f"Unknown scope: {scope}")

    def end_request(self, request_id: str):
        if request_id in self.request_contexts:
            # Limpeza de referências do container
            del self.request_contexts[request_id]
            print(f"🧹 Request {request_id} context cleaned.")

    def end_session(self, session_id: str):
        if session_id in self.session_contexts:
            # Limpeza de referências do container
            del self.session_contexts[session_id]
            print(f"🧹 Session {session_id} context cleaned.")


# --- Teste Principal ---
def run_test():
    container = DependencyContainer()
    
    # 1. Registro de Serviços
    container.register(Service, Scope.SINGLETON, lambda: Service("GlobalService"))
    container.register(Service, Scope.TRANSIENT, lambda: Service("TransientService"))
    container.register(Service, Scope.REQUEST, lambda: Service("RequestService"))
    container.register(Service, Scope.SESSION, lambda: Service("SessionService"))

    # IDs de Contexto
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
    print("TESTE 2: Transient (Deve ser um objeto novo a cada chamada)")
    t1_a = container.get_instance(Service)
    t1_b = container.get_instance(Service)
    assert t1_a.id != t1_b.id
    print(f"✅ Transient OK (Novidade): IDs {t1_a.id} e {t1_b.id} são diferentes.")

    print("\n=====================================================")
    print("TESTE 3: Request (Isolamento entre requisições)")
    r1_a = container.get_instance(Service, request_id=req1_id)
    assert r1_a.id != s1_a.id # Deve ser diferente de Singleton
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
    assert se1_a.id != r1_a.id # Deve ser diferente de Request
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