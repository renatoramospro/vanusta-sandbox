import unittest

# Simulação de um orquestrador de fluxo de negócio
def execute_credit_flow(data):
    """Executa o fluxo de crédito com múltiplas decisões condicionais."""
    audit_log = []
    
    # Passo 1: Elegibilidade Inicial
    if not data.get('is_eligible'):
        audit_log.append("Caminho 1: Inelegível - Fim.")
        return "REJEITADO_INICIAL", audit_log
    
    # Passo 2: Score de Crédito
    if data.get('credit_score', 0) < 600:
        audit_log.append("Caminho 2: Score Baixo - Revisão Manual.")
        return "REVISAO_MANUAL", audit_log
    
    # Passo 3: Histórico de Pagamentos
    if not data.get('good_payment_history'):
        audit_log.append("Caminho 3: Histórico Ruim - Rejeitado.")
        return "REJEITADO_HISTORICO", audit_log
    
    # Passo 4: Decisão de Risco (Baseado em renda)
    if data.get('income') < 50000:
        audit_log.append("Caminho 4: Renda Baixa - Revisão Manual.")
        return "REVISAO_MANUAL", audit_log
    
    # Passo 5: Ação Final
    if data.get('is_high_risk_flag'):
        audit_log.append("Caminho 5: Alto Risco Detectado - Revisão Manual.")
        return "REVISAO_MANUAL", audit_log
    else:
        audit_log.append("Caminho 5: Todos OK - APROVADO.")
        return "APROVADO", audit_log

class TestCreditFlowOrchestration(unittest.TestCase):
    
    def test_all_decision_paths(self):
        """Testa explicitamente todos os caminhos de decisão possíveis (5+ condicionais)."""
        
        # Cenário 1: Caminho de Sucesso Total (Aprovado)
        data_success = {'is_eligible': True, 'credit_score': 750, 'good_payment_history': True, 'income': 100000, 'is_high_risk_flag': False}
        status, log = execute_credit_flow(data_success)
        self.assertEqual(status, "APROVADO")
        self.assertIn("Caminho 5: Todos OK - APROVADO.", log)

        # Cenário 2: Caminho 1 (Inelegível)
        data_c1 = {'is_eligible': False, 'credit_score': 750, 'good_payment_history': True, 'income': 100000, 'is_high_risk_flag': False}
        status, log = execute_credit_flow(data_c1)
        self.assertEqual(status, "REJEITADO_INICIAL")
        self.assertIn("Caminho 1: Inelegível - Fim.", log)

        # Cenário 3: Caminho 2 (Score Baixo)
        data_c2 = {'is_eligible': True, 'credit_score': 550, 'good_payment_history': True, 'income': 100000, 'is_high_risk_flag': False}
        status, log = execute_credit_flow(data_c2)
        self.assertEqual(status, "REVISAO_MANUAL")
        self.assertIn("Caminho 2: Score Baixo - Revisão Manual.", log)

        # Cenário 4: Caminho 3 (Histórico Ruim)
        data_c3 = {'is_eligible': True, 'credit_score': 750, 'good_payment_history': False, 'income': 100000, 'is_high_risk_flag': False}
        status, log = execute_credit_flow(data_c3)
        self.assertEqual(status, "REJEITADO_HISTORICO")
        self.assertIn("Caminho 3: Histórico Ruim - Rejeitado.", log)

        # Cenário 5: Caminho 4 (Renda Baixa)
        data_c4 = {'is_eligible': True, 'credit_score': 750, 'good_payment_history': True, 'income': 40000, 'is_high_risk_flag': False}
        status, log = execute_credit_flow(data_c4)
        self.assertEqual(status, "REVISAO_MANUAL")
        self.assertIn("Caminho 4: Renda Baixa - Revisão Manual.", log)

        # Cenário 6: Caminho 5 (Alto Risco)
        data_c5 = {'is_eligible': True, 'credit_score': 750, 'good_payment_history': True, 'income': 100000, 'is_high_risk_flag': True}
        status, log = execute_credit_flow(data_c5)
        self.assertEqual(status, "REVISAO_MANUAL")
        self.assertIn("Caminho 5: Alto Risco Detectado - Revisão Manual.", log)

if __name__ == '__main__':
    # Executa os testes e garante saída observável
    unittest.main(argv=['first-arg-is-ignored'], exit=False)