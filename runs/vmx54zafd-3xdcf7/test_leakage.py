import logging
import json
import pytest
from typing import Dict, Any

# Configuração de logging para simular diferentes níveis
# Usamos um handler de teste simples para capturar logs em vez de depender da saída padrão
log_capture = []
class TestHandler(logging.Handler):
    def emit(self, record):
        log_capture.append(self.format(record))

logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')
test_handler = TestHandler()
logging.getLogger(__name__).addHandler(test_handler)
logger = logging.getLogger(__name__)

# Dados sensíveis simulados
PII_EMAIL = "user@example.com"
CREDENTIAL = "secret_password_123"
SENSITIVE_DATA = {"email": PII_EMAIL, "password": CREDENTIAL}

class SensitiveDataError(Exception):
    """Exceção que carrega dados sensíveis internamente."""
    def __init__(self, data: Dict[str, Any]):
        self.sensitive_data = data
        super().__init__("Erro de processamento com dados sensíveis.")

def handle_error(e: SensitiveDataError) -> Dict[str, Any]:
    """
    Simula o tratamento de erro: loga e prepara resposta HTTP.
    Deve sanitizar antes de logar e antes de retornar.
    """
    # 1. Sanitização para Log: Apenas mensagem genérica.
    safe_log_message = f"Erro de processamento detectado. ID de transação: XYZ123."
    logger.error(safe_log_message)

    # 2. Sanitização para Resposta: Resposta genérica.
    safe_response = {
        "status": "error",
        "message": "Ocorreu um erro interno. Contate suporte com ID XYZ123."
    }
    return safe_response

def test_error_handling_no_leakage():
    """
    Testa se PII/Credenciais não vazam em logs ou respostas de erro.
    """
    # Resetar capturador de logs
    log_capture.clear()
    
    # 1. Simular erro
    error = SensitiveDataError(SENSITIVE_DATA)
    
    # 2. Processar erro
    response = handle_error(error)
    
    # 3. Verificação de Resposta (API/HTTP)
    response_json = json.dumps(response)
    
    # Assert que dados sensíveis NÃO estão na resposta
    assert PII_EMAIL not in response_json, "FALHA: PII detectado na resposta de erro."
    assert CREDENTIAL not in response_json, "FALHA: Credencial detectada na resposta de erro."
    
    # 4. Verificação de Log
    # Assert que a mensagem de log capturada é a segura, e não contém dados sensíveis
    log_content = log_capture[0] if log_capture else ""
    assert "Erro de processamento detectado. ID de transação: XYZ123." in log_content, "FALHA: Log não foi sanitizado corretamente."
    assert PII_EMAIL not in log_content, "FALHA: PII detectado no log."
    assert CREDENTIAL not in log_content, "FALHA: Credencial detectada no log."

if __name__ == "__main__":
    # Este bloco é mantido apenas para fins de depuração local, mas o teste será rodado via pytest
    print("Execute este arquivo usando 'pytest test_leakage.py'")