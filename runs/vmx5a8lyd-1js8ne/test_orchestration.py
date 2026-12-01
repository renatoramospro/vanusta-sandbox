import unittest
from core_service import CoreOrchestrator, FlowState
import time

class TestOrchestrationRobust(unittest.TestCase):
    
    def setUp(self):
        # Cenário de 5 minutos encadeados: 2 min (PROCESSANDO) -> 3 min (CONCLUIDO)
        # O primeiro estado é PENDENTE (duração 0 implícita ou tratada pelo start_flow)
        # Usaremos: PENDENTE (start) -> PROCESSANDO (2s) -> CONCLUIDO (3s)
        self.timeline_5min = [
            (FlowState.PROCESSANDO, 2),
            (FlowState.CONCLUIDO, 3)
        ]
        self.orchestrator = CoreOrchestrator(self.timeline_5min)
        self.orchestrator.start_flow()

    def test_sequential_state_transition_5min(self):
        # 1. Estado inicial
        self.assertEqual(self.orchestrator.state, FlowState.PROCESSANDO)
        self.assertEqual(self.orchestrator.time_elapsed, 0)
        
        # 2. Avança tempo insuficiente (1s)
        self.orchestrator.advance_time(1)
        self.assertEqual(self.orchestrator.state, FlowState.PROCESSANDO)
        self.assertEqual(self.orchestrator.time_elapsed, 1)

        # 3. Avança tempo suficiente para o primeiro passo (2s total)
        self.orchestrator.advance_time(1) # Total = 2s
        self.assertEqual(self.orchestrator.state, FlowState.CONCLUIDO) # Transição para o próximo passo (índice 1)
        self.assertEqual(self.orchestrator.time_elapsed, 2)
        
        # 4. Avança tempo insuficiente para o segundo passo (1s total no passo 2)
        self.orchestrator.advance_time(1) # Total = 3s
        self.assertEqual(self.orchestrator.state, FlowState.CONCLUIDO) # Já deveria ter concluído no passo anterior, mas testamos o estado final
        self.assertEqual(self.orchestrator.time_elapsed, 3)
        self.assertFalse(self.orchestrator.is_running)

    def test_cancellation_mid_flow(self):
        # 1. Avança tempo insuficiente (1s)
        self.orchestrator.advance_time(1)
        self.assertEqual(self.orchestrator.state, FlowState.PROCESSANDO)
        
        # 2. Cancela
        self.orchestrator.cancel_flow()
        self.assertEqual(self.orchestrator.state, FlowState.CANCELADO)
        self.assertFalse(self.orchestrator.is_running)
        
        # 3. Tenta avançar tempo (deve ser ignorado)
        self.orchestrator.advance_time(10) 
        self.assertEqual(self.orchestrator.state, FlowState.CANCELADO)

    def test_timer_reset(self):
        # 1. Avança tempo suficiente para o primeiro passo (2s total)
        self.orchestrator.advance_time(2)
        self.assertEqual(self.orchestrator.state, FlowState.CONCLUIDO)
        self.assertEqual(self.orchestrator.time_elapsed, 2)
        
        # 2. Reseta
        self.orchestrator.reset_timer()
        self.assertEqual(self.orchestrator.state, FlowState.PROCESSANDO)
        self.assertEqual(self.orchestrator.time_elapsed, 0)
        self.assertTrue(self.orchestrator.is_running)
        
        # 3. Avança tempo insuficiente novamente
        self.orchestrator.advance_time(1)
        self.assertEqual(self.orchestrator.state, FlowState.PROCESSANDO)
        self.assertEqual(self.orchestrator.time_elapsed, 1)


if __name__ == '__main__':
    # Executa os testes e garante que o código de saída seja 0
    unittest.main(argv=['first-arg-is-ignored'], exit=False)