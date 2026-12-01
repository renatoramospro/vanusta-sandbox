import logging
import contextvars
import uuid
import json
import pytest
from typing import Dict
import sys
import io

# --- Mecanismo de Propagação de Contexto ---
# Inicializa com valores seguros, não mutáveis se possível, mas o padrão é um dict
request_context = contextvars.ContextVar('request_context', default={'request_id': 'N/A', 'tenant_id': 'N/A'})

def set_request_context(request_id: str, tenant_id: str):
    # Correção de segurança: Garante que estamos definindo um novo estado, não mutando um objeto compartilhado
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
        # Retorna string JSON
        return json.dumps(log_record)

# --- Configuração do Logger ---
def setup_logging(log_level=logging.INFO):
    """Configura o logger raiz para usar o formatador estruturado."""
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # Limpa handlers existentes para garantir reprodutibilidade do teste
    if logger.hasHandlers():
        logger.handlers.clear()
        
    handler = logging.StreamHandler(sys.stderr) # Configura explicitamente para stderr
    formatter = ContextualJsonFormatter(datefmt="%Y-%m-%dT%H:%M:%S")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

# --- Teste Pytest ---
def test_context_injection_in_info_and_error(capsys):
    """
    Testa se request_id e tenant_id são injetados em logs INFO e ERROR
    usando pytest capsys para capturar stderr/stdout de forma robusta.
    """
    test_request_id = str(uuid.uuid4())
    test_tenant_id = "TENANT_ALPHA_123"
    
    # Configura o logger
    logger = setup_logging(log_level=logging.INFO)
    
    # Define o contexto para esta execução de teste
    token = set_request_context(test_request_id, test_tenant_id)
    
    try:
        # 1. Log INFO (Critério de Sucesso)
        logger.info("Processamento da requisição iniciada.")
        
        # 2. Log ERROR (Critério de Sucesso)
        try:
            1 / 0
        except ZeroDivisionError:
            logger.error("Falha crítica durante o cálculo.", exc_info=True)
        
        # 3. Log DEBUG (Verificação de escopo)
        logger.debug("Este log de DEBUG não deve aparecer na saída se o nível for INFO.")

    finally:
        # Restaura o contexto original após o teste
        request_context.reset(token)

    # Captura a saída (capsys captura stdout e stderr)
    captured = capsys.readouterr()
    
    # Os logs estruturados são escritos em stderr pelo StreamHandler configurado
    output = captured.err
    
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