import logging
import contextvars
import uuid
import json
from typing import Optional

# 1. Mecanismo de Propagação de Contexto (Simulando AsyncLocal/ContextVars)
# Usamos contextvars para suportar chamadas assíncronas, crucial em Core.
request_context = contextvars.ContextVar('request_context', default={'request_id': 'N/A', 'tenant_id': 'N/A'})

def set_request_context(request_id: str, tenant_id: str):
    """Define o contexto de fluxo para a requisição atual."""
    request_context.set({'request_id': request_id, 'tenant_id': tenant_id})

def get_request_context() -> dict:
    """Retorna o contexto atual."""
    return request_context.get()

# 2. Formatter Estruturado (JSON)
class ContextualJsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        # Obtém o contexto atual no momento da formatação
        context = get_request_context()
        
        # Cria o dicionário de log estruturado
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger_name": record.name,
            "request_id": context['request_id'],  # Injeção automática
            "tenant_id": context['tenant_id']    # Injeção automática
        }
        return json.dumps(log_record)

# 3. Configuração do Logger
def setup_logging():
    """Configura o logger raiz para usar o formatador estruturado."""
    logger = logging.getLogger("vanusta_core")
    logger.setLevel(logging.DEBUG) # Configura para capturar todos os níveis
    
    # Remove handlers existentes para garantir um teste limpo
    if logger.hasHandlers():
        logger.handlers.clear()
        
    handler = logging.StreamHandler()
    formatter = ContextualJsonFormatter(datefmt='%Y-%m-%dT%H:%M:%S')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

# 4. Fluxo de Teste
def run_test_flow():
    logger = setup_logging()
    
    # Setup do contexto de teste
    test_request_id = str(uuid.uuid4())
    test_tenant_id = "TENANT_ALPHA_123"
    set_request_context(test_request_id, test_tenant_id)
    
    print(f"--- Iniciando Fluxo de Teste com Request ID: {test_request_id} e Tenant ID: {test_tenant_id} ---")
    
    # Geração de logs em diferentes níveis (INFO e superior)
    logger.info("Processamento da requisição iniciada.")
    
    # Simulação de um erro (nível ERROR)
    try:
        1 / 0
    except ZeroDivisionError:
        logger.error("Falha crítica durante o cálculo.", exc_info=True)
        
    # Teste de cobertura de nível mais baixo (DEBUG) para refutar o equívoco
    logger.debug("Este log de DEBUG deve ser capturado pelo logger, mas não precisa ser validado pelo critério INFO+.")
    
    print("--- Fluxo de Teste Concluído. Verifique a saída JSON acima. ---")

if __name__ == "__main__":
    run_test_flow()
    # A verificação de sucesso será feita analisando a saída impressa (JSON)
    # O código termina com 0 se a execução for bem-sucedida.