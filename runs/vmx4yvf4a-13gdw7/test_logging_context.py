import logging
import contextvars
import uuid
import json
import pytest
from typing import Dict

# --- Mecanismo de Propagação de Contexto ---
request_context = contextvars.ContextVar('request_context', default={'request_id': 'N/A', 'tenant_id': 'N/A'})

def set_request_context(request_id: str, tenant_id: str):
    request_context.set({'request_id': request_id, 'tenant_id': tenant_id})

def get_request_context() -> Dict[str, str]:
    return request_context.get()

# --- Formatter Estruturado (JSON) ---
class ContextualJsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        context = get_request_context()
        log_record = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger_name": record.name,
            "request_id": context['request_id'],
            "tenant_id": context['tenant_id']
        }
        return json.dumps(log_record)

# --- Configuração do Logger ---
def setup_logging(log_level=logging.INFO):
    """Configura o logger raiz para usar o formatador estruturado."""
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # Limpa handlers existentes para garantir reprodutibilidade do teste
    if logger.hasHandlers():
        logger.handlers.clear()
        
    handler = logging.StreamHandler()
    formatter = ContextualJsonFormatter(datefmt='%Y-%m-%dT%H:%M:%S')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

# --- Teste Pytest ---
def test_context_injection_in_info_and_error():
    """
    Testa se request_id e tenant_id são injetados em logs INFO e ERROR
    usando pytest para garantir execução correta.
    """
    test_request_id = str(uuid.uuid4())
    test_tenant_id = "TENANT_ALPHA_123"
    
    # Captura de logs do StreamHandler (stdout)
    import io
    from contextlib import redirect_stdout

    # Configura o logger para capturar na saída padrão
    logger = setup_logging(log_level=logging.INFO)
    
    f = io.StringIO()
    with redirect_stdout(f):
        # Define o contexto antes de iniciar o fluxo
        set_request_context(test_request_id, test_tenant_id)
        
        # 1. Log INFO (Critério de Sucesso)
        logger.info("Processamento da requisição iniciada.")
        
        # 2. Log ERROR (Critério de Sucesso)
        try:
            1 / 0
        except ZeroDivisionError:
            logger.error("Falha crítica durante o cálculo.", exc_info=True)
        
        # 3. Log DEBUG (Para verificar robustez, mas não obrigatório pelo critério)
        logger.debug("Este log de DEBUG não deve aparecer na saída se o nível for INFO.")

    output = f.getvalue()
    
    # Parsing dos logs gerados (deve haver 2 linhas JSON: INFO e ERROR)
    log_lines = [line.strip() for line in output.splitlines() if line.strip()]
    
    assert len(log_lines) == 2, f"Esperado 2 logs (INFO e ERROR), mas encontrei {len(log_lines)}. Saída: {output}"
    
    # Validação de cada log
    for line in log_lines:
        try:
            log_data = json.loads(line)
            # Critério de Sucesso: presença obrigatória dos campos
            assert 'request_id' in log_data and log_data['request_id'] == test_request_id, "request_id ausente ou incorreto"
            assert 'tenant_id' in log_data and log_data['tenant_id'] == test_tenant_id, "tenant_id ausente ou incorreto"
            # Validação de nível (INFO ou ERROR)
            assert log_data['level'] in ['INFO', 'ERROR'], f"Nível de log inesperado: {log_data['level']}"
        except json.JSONDecodeError:
            pytest.fail(f"Linha não é JSON válido: {line}")

    print(f"\n--- TESTE CONCLUÍDO COM SUCESSO. Logs validados para Request ID: {test_request_id} e Tenant ID: {test_tenant_id} ---")
