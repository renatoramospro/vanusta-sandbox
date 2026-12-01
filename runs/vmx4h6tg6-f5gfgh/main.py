import pytest
from unittest.mock import MagicMock

# --- Módulo Simulador de Dependência Externa ---
class ExternalServiceError(Exception):
    """Exceção simulada para falhas de serviço."""
    pass

class ExternalService:
    """Simula uma dependência externa (ex: API de Pagamento)."""
    def processar_pagamento(self, dados):
        # Em produção, faria chamada HTTP
        return {"status": "success", "transaction_id": "TX123"}

# --- Fluxo Crítico de Processamento (Vanusta-Core) ---
class Processador:
    """Representa o fluxo crítico que depende do serviço externo."""
    def __init__(self, service: ExternalService):
        self.service = service

    def executar_pagamento(self, dados):
        try:
            resultado = self.service.processar_pagamento(dados)
            if resultado.get("status") == "success":
                return True, "Pagamento concluído"
            else:
                return False, "Status de pagamento inesperado"
        except ExternalServiceError as e:
            # Comportamento de tratamento esperado: falha controlada
            return False, f"Falha de serviço: {e}"
        except Exception as e:
            # Captura outras falhas inesperadas
            return False, f"Erro desconhecido: {e}"

# --- Teste de Integração com Fault Injection ---
def test_pagamento_falha_simulada():
    """
    Testa o cenário de falha simulada (ExternalServiceError)
    e verifica se o Processador trata corretamente (retorna False e mensagem de erro).
    """
    # 1. Preparação: Mockar o serviço para forçar a falha
    mock_service = MagicMock(spec=ExternalService)
    # Configura o mock para levantar a exceção esperada
    mock_service.processar_pagamento.side_effect = ExternalServiceError("Gateway fora do ar")

    # 2. Execução: Injetar o mock no Processador
    processador = Processador(mock_service)
    dados = {"valor": 100}

    # 3. Verificação: O resultado deve indicar falha e a mensagem deve conter o erro simulado
    sucesso, mensagem = processador.executar_pagamento(dados)

    assert sucesso is False, "O processador deveria ter falhado ao receber a exceção."
    assert "Falha de serviço: Gateway fora do ar" in mensagem, "A mensagem de erro não refletiu a falha simulada corretamente."

# Execução do teste (simulando pytest)
if __name__ == "__main__":
    try:
        test_pagamento_falha_simulada()
        print("✅ Teste de integração de falha simulada executado com sucesso. Comportamento de tratamento validado.")
    except AssertionError as e:
        print(f"❌ Teste FALHOU: {e}")
    except Exception as e:
        print(f"❌ Erro inesperado durante a execução: {e}")
