import unittest
from unittest.mock import MagicMock, patch

# Simulação da camada de domínio/orquestração
class CoreOrchestrator:
    """Responsável por orquestrar o fluxo, delegando a decisão de negócio."""
    def __init__(self, rule_service):
        self.rule_service = rule_service

    def execute_flow(self, data):
        try:
            # 1. Chama o serviço externo
            rule_result = self.rule_service.evaluate(data)
            
            # 2. Lógica de orquestração baseada na resposta
            if rule_result['status'] == 'APPROVED':
                return f"Fluxo concluído com sucesso para {data['id']}"
            elif rule_result['status'] == 'REJECTED':
                return f"Fluxo rejeitado pela regra para {data['id']}"
            else:
                # Caso inesperado na resposta do serviço
                raise ValueError(f"Status de regra desconhecido: {rule_result['status']}")
        except TimeoutError:
            # Tratamento de falha de infraestrutura/rede
            return "Erro de orquestração: Timeout ao chamar serviço de regras."
        except Exception as e:
            # Tratamento de erros de comunicação/serialização
            return f"Erro de orquestração não tratado: {type(e).__name__}"

class TestOrchestration(unittest.TestCase):
    def setUp(self):
        # Mock do serviço de regras externo
        self.mock_rule_service = MagicMock()
        self.orchestrator = CoreOrchestrator(self.mock_rule_service)
        self.test_data = {"id": 123, "value": 100}

    def test_scenario_success(self):
        # Cenário 1: Sucesso (Regra Aprovada)
        self.mock_rule_service.evaluate.return_value = {'status': 'APPROVED', 'reason': 'OK'}
        result = self.orchestrator.execute_flow(self.test_data)
        self.assertEqual(result, "Fluxo concluído com sucesso para 123")

    def test_scenario_rejected(self):
        # Cenário 2: Regra Negada
        self.mock_rule_service.evaluate.return_value = {'status': 'REJECTED', 'reason': 'Limite excedido'}
        result = self.orchestrator.execute_flow(self.test_data)
        self.assertEqual(result, "Fluxo rejeitado pela regra para 123")

    def test_scenario_timeout(self):
        # Cenário 3: Timeout (Simulando falha de infraestrutura/rede)
        self.mock_rule_service.evaluate.side_effect = TimeoutError("Connection timed out")
        result = self.orchestrator.execute_flow(self.test_data)
        self.assertEqual(result, "Erro de orquestração: Timeout ao chamar serviço de regras.")

    def test_scenario_external_error(self):
        # Cenário 4: Erro de comunicação/serialização (Simulando erro não esperado do serviço)
        self.mock_rule_service.evaluate.side_effect = ConnectionRefusedError("Service unavailable")
        result = self.orchestrator.execute_flow(self.test_data)
        # Deve ser capturado pelo bloco 'except Exception as e'
        self.assertIn("Erro de orquestração não tratado: ConnectionRefusedError", result)

if __name__ == '__main__':
    # Executa os testes e garante que o código de saída seja 0
    unittest.main(argv=['first-arg-is-ignored'], exit=False)