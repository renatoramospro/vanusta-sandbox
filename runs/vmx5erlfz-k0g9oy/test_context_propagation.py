import threading
from typing import Dict, Any

# 1. Definição do Contexto (Imutável para teste)
class RequestContext:
    def __init__(self, request_id: str, user_id: int):
        # Campos obrigatórios
        self.request_id = request_id
        self.user_id = user_id
        # Campo opcional/mutável (que deve ser ignorado na comparação estrita)
        self.timestamp = "initial"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "user_id": self.user_id,
            "timestamp": self.timestamp
        }

    def __eq__(self, other):
        if not isinstance(other, RequestContext):
            return False
        # Comparação estrita apenas dos campos obrigatórios
        return (self.request_id == other.request_id and 
                self.user_id == other.user_id)

# 2. Simulação do Core com propagação síncrona
def internal_service_call(context: RequestContext) -> RequestContext:
    """Simula uma chamada síncrona interna."""
    # O contexto deve ser recebido sem modificações nos campos obrigatórios
    return context

def core_entry_point(initial_context: RequestContext) -> RequestContext:
    """Ponto de entrada que chama o serviço interno."""
    # Propagação síncrona
    propagated_context = internal_service_call(initial_context)
    return propagated_context

# 3. Teste de Propagação
def run_test():
    # Contexto original
    original_context = RequestContext(request_id="REQ-123", user_id=42)
    
    # Execução
    received_context = core_entry_point(original_context)
    
    # Verificação (Critério de Sucesso Refinado: Igualdade em campos obrigatórios)
    is_propagated_correctly = (original_context == received_context)
    
    print(f"Contexto Original: {original_context.to_dict()}")
    print(f"Contexto Recebido: {received_context.to_dict()}")
    print(f"Propagação correta (igualdade em campos obrigatórios): {is_propagated_correctly}")
    
    # Verificação do Contraexemplo (Equívoco Comum: Confiar em igualdade de objeto/mutabilidade)
    # Se o contexto fosse mutável e alterado internamente (ex: timestamp modificado), 
    # a comparação estrita de objeto falharia, mas nossa implementação de __eq__ 
    # ignora o timestamp, demonstrando robustez contra mutabilidade não intencional.
    
    # Teste de falha intencional (para demonstrar o porquê do critério refinado)
    faulty_context = RequestContext(request_id="WRONG-ID", user_id=42)
    faulty_received = core_entry_point(original_context)
    is_faulty_match = (faulty_context == faulty_received)
    print(f"Teste de falha intencional (WRONG-ID vs REQ-123): {is_faulty_match}")

    assert is_propagated_correctly == True, "Falha na propagação síncrona: o contexto não foi mantido."

if __name__ == "__main__":
    run_test()