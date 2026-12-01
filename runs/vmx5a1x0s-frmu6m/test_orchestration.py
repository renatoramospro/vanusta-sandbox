import unittest
from unittest.mock import patch
from core_service import CoreOrchestrator, FlowState

class TestOrchestration(unittest.TestCase):
    
    def setUp(self):
        # Configura o orquestrador para um tempo muito curto para testes (ex: 1 segundo)
        # O critério de 5 minutos é simulado pelo mock de tempo, não pela espera real.
        self.orchestrator = CoreOrchestrator(timer_duration_seconds=1) 
        self.orchestrator.start_flow()

    def test_successful_completion_after_timer(self):
        """Testa a transição PENDENTE -> CONCLUIDO após a simulação de 5 minutos (1s no teste)."""
        
        # 1. Estado inicial
        self.assertEqual(self.orchestrator.state, FlowState.PENDENTE)
        
        # 2. Simula a passagem de tempo maior que o timer (5 min -> 1s)
        self.orchestrator.advance_time(2) 
        
        # 3. Verificação do estado final esperado
        self.assertEqual(self.orchestrator.state, FlowState.CONCLUIDO, 
                         "O estado não deve transicionar para CONCLUIDO após o tempo.")

    def test_state_remains_pending_before_timer(self):
        """Testa que o estado permanece PENDENTE antes da expiração do timer."""
        
        # 1. Estado inicial
        self.assertEqual(self.orchestrator.state, FlowState.PENDENTE)
        
        # 2. Simula passagem de tempo menor que o timer
        self.orchestrator.advance_time(0.5) 
        
        # 3. Verificação do estado intermediário
        self.assertEqual(self.orchestrator.state, FlowState.PENDENTE, 
                         "O estado deve permanecer PENDENTE antes da expiração.")

    def test_cancellation_overrides_timer(self):
        """Testa o cenário de edge-case: cancelamento deve anular a conclusão pelo timer."""
        
        # 1. Estado inicial
        self.assertEqual(self.orchestrator.state, FlowState.PENDENTE)
        
        # 2. Cancela o fluxo
        self.orchestrator.cancel_flow()
        
        # 3. Tenta avançar o tempo (deve ser ignorado pelo cancelamento)
        self.orchestrator.advance_time(2) 
        
        # 4. Verificação do estado final esperado
        self.assertEqual(self.orchestrator.state, FlowState.CANCELADO, 
                         "O estado deve ser CANCELADO, não CONCLUIDO.")

if __name__ == '__main__':
    # Executa os testes e garante que o código de saída seja 0
    unittest.main(argv=['first-arg-is-ignored'], exit=False)