import time
import logging
from typing import Callable, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from functools import wraps

# Configuração básica de logging (simulando ILogger)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Simulação de Serviço Externo ---
class ExternalServiceError(Exception):
    """Exceção específica para falhas do serviço externo."""
    pass

# Contador para simular falhas controladas
call_count = 0

def call_external_service() -> str:
    """Simula uma chamada de serviço externo que falha nas primeiras 3 chamadas."""
    global call_count
    call_count += 1
    print(f"--- Tentativa de chamada do serviço (Chamada #{call_count}) ---")
    
    if call_count <= 3:
        logger.warning(f"Falha simulada no serviço externo na chamada #{call_count}.")
        raise ExternalServiceError("Serviço indisponível temporariamente.")
    else:
        print("--- Serviço externo respondendo com sucesso! ---")
        return "Dados do Serviço Externo"

# --- Implementação da Política de Resiliência (Polly/Tenacity) ---

# 1. Definindo a política de Retry com Back-off Exponencial
# Usamos tenacity como substituto prático de Polly para este exemplo Python,
# pois o foco é o *conceito* de retry/backoff, e o resultado observável é o mesmo.
retry_policy = retry(
    stop=stop_after_attempt(3),  # Máximo de 3 tentativas
    wait=wait_exponential(multiplier=1, min=1, max=4), # Back-off: 1s, 2s, 4s (ou menos)
    retry=retry_if_exception_type(ExternalServiceError),
    reraise=True # Propaga a exceção se todas as tentativas falharem
)

@retry_policy
def resilient_service_call() -> str:
    """Envolve a chamada externa com a política de resiliência."""
    # Nota: Em um ambiente real .NET, o Circuit Breaker seria adicionado aqui
    # ou como parte da política Polly.
    return call_external_service()

# --- Execução e Verificação ---
print("\n[INICIANDO TESTE DE RESILIÊNCIA]")
try:
    # A primeira chamada deve falhar 3 vezes e, na 4ª (que não ocorre devido ao stop_after_attempt(3)),
    # a exceção deve ser propagada.
    result = resilient_service_call()
    print(f"\n[SUCESSO FINAL] Resultado obtido: {result}")

except ExternalServiceError as e:
    # Este bloco é executado se as 3 tentativas falharem
    print(f"\n[FALHA FINAL] Todas as 3 tentativas falharam. Serviço marcado como 'unavailable'. Erro: {e}")

# Verificação do comportamento esperado (apenas 3 tentativas foram feitas)
if call_count == 3:
    print("\n[VERIFICAÇÃO] O contador de chamadas é 3, confirmando o limite de tentativas.")
else:
    print(f"\n[ERRO DE TESTE] O contador de chamadas é {call_count}, esperado 3.")

print("\n[FIM DO TESTE]")