import unittest
# Simulação de um ambiente Pact Broker/Test Runner
class MockPactBroker:
    def __init__(self):
        # Pact esperado pelo Consumidor
        self.expected_pact = {"consumer": "C1", "interaction": "get_user", "response_schema": {"id": "integer", "name": "string"}}
        # Implementação atual do Provedor (com drift: remove 'name')
        self.provider_implementation = {"id": "integer"}

    def check_contract(self, pact):
        # Simulação de verificação: se o pact exige 'name' e o provedor não tem, é drift
        if "name" in pact["response_schema"] and "name" not in self.provider_implementation:
            return False, "Drift detected: 'name' field missing in provider implementation."
        return True, "Contract matches."

class TestContractDrift(unittest.TestCase):
    def test_drift_detection_blocks_deployment(self):
        broker = MockPactBroker()
        is_valid, message = broker.check_contract(broker.expected_pact)
        
        # O critério de sucesso exige que o drift seja detectado e bloqueie (False)
        self.assertFalse(is_valid, "O sistema falhou em detectar o drift, permitindo deploy incorreto.")
        self.assertIn("Drift detected", message)

if __name__ == '__main__':
    # Executa o teste e garante que o código de saída seja 0 se o teste passar (ou seja, se o drift for detectado corretamente)
    unittest.main(argv=['first-arg-is-ignored'], exit=False)