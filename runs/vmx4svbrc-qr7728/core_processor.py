import uuid
import datetime
from typing import Dict, Any, Union

# Definição do Schema de Erro Estruturado
ErrorResponse = Dict[str, Any]

def create_error(code: str, message: str, category: str, details: Dict[str, Any] = None) -> ErrorResponse:
    """Cria um objeto de erro estruturado conforme o padrão Vanusta Core."""
    return {
        "code": code,
        "message": message,
        "category": category,
        "details": details if details is not None else {},
        "correlationId": str(uuid.uuid4()),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

def process_transaction(amount: float, user_id: int) -> Union[Dict[str, Any], ErrorResponse]:
    """
    Simula um fluxo Core que pode falhar por negócio ou infraestrutura.
    Retorna sucesso (dict) ou erro estruturado (ErrorResponse).
    """
    correlation_id = str(uuid.uuid4()) # Simulação de contexto de fluxo

    # 1. Simulação de Falha de Negócio (Saldo Insuficiente)
    if amount > 1000:
        return create_error(
            code="ERR_BUSINESS_001",
            message="Valor da transação excede o limite permitido.",
            category="BUSINESS",
            details={"limit": 1000.0, "requested": amount}
        )

    # 2. Simulação de Falha de Infraestrutura (Falha de DB)
    if user_id == 999:
        # Em vez de raise DatabaseConnectionError, retornamos o objeto estruturado
        return create_error(
            code="ERR_INFRA_002",
            message="Falha ao conectar ao serviço de persistência.",
            category="INFRASTRUCTURE",
            details={"service": "DB_SERVICE"}
        )

    # 3. Sucesso
    return {"status": "SUCCESS", "transactionId": str(uuid.uuid4()), "amount": amount}

# --- Teste de Execução ---
print("--- Teste 1: Sucesso ---")
result_success = process_transaction(amount=100.0, user_id=1)
print(f"Resultado: {result_success}")

print("\n--- Teste 2: Falha de Negócio (Retorno Estruturado) ---")
result_business_fail = process_transaction(amount=1500.0, user_id=1)
print(f"Resultado: {result_business_fail}")

print("\n--- Teste 3: Falha de Infraestrutura (Retorno Estruturado) ---")
result_infra_fail = process_transaction(amount=100.0, user_id=999)
print(f"Resultado: {result_infra_fail}")

# Verificação de que o padrão foi aplicado (não houve exceção não tratada)
try:
    # Se o código chegar aqui sem exceção, o padrão funcionou.
    assert isinstance(result_business_fail, dict) and result_business_fail.get("category") == "BUSINESS"
    assert isinstance(result_infra_fail, dict) and result_infra_fail.get("category") == "INFRASTRUCTURE"
    print("\nVerificação de Padrão: Sucesso. Todos os caminhos de falha retornaram o objeto estruturado, sem exceções não tratadas.")
except AssertionError as e:
    print(f"\nVerificação de Padrão: FALHA. {e}")