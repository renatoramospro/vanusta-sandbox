import os
import unittest
from core_flow import CoreFlow
from injector import load_config

class TestCoreFlowInjection(unittest.TestCase):
    
    def setUp(self):
        # Limpa variáveis de ambiente antes de cada teste para isolamento
        self.original_env = dict(os.environ)
        os.environ.clear()

    def tearDown(self):
        # Restaura o ambiente original
        os.environ.clear()
        os.environ.update(self.original_env)

    def test_injection_success_all_set(self):
        """Testa injeção de três variáveis distintas com valores específicos."""
        os.environ["LOG_LEVEL"] = "DEBUG"
        os.environ["MAX_RETRIES"] = "5"
        os.environ["API_ENDPOINT"] = "production_api"
        
        config = load_config()
        self.assertEqual(config["log_level"], "DEBUG")
        self.assertEqual(config["max_retries"], 5)
        self.assertEqual(config["api_endpoint"], "production_api")
        
        flow = CoreFlow(config["log_level"], config["max_retries"])
        # Validação Funcional: Com retries > 2, deve imprimir a mensagem de alta tolerância
        import io, sys
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        flow.execute()
        sys.stdout = old_stdout
        self.assertIn("Executando com alta tolerância a falhas (Retries > 2).", redirected_output.getvalue())

    def test_injection_default_values_when_missing(self):
        """Testa o comportamento quando as variáveis não estão definidas (Validação de Configuração)."""
        # Nenhuma variável de ambiente definida
        config = load_config()
        self.assertEqual(config["log_level"], "INFO") # Padrão
        self.assertEqual(config["max_retries"], 3)    # Padrão
        self.assertEqual(config["api_endpoint"], "default_api") # Padrão
        
        flow = CoreFlow(config["log_level"], config["max_retries"])
        # Validação Funcional: Com retries <= 2, deve imprimir a mensagem padrão
        import io, sys
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        flow.execute()
        sys.stdout = old_stdout
        self.assertIn("Executando com tolerância padrão.", redirected_output.getvalue())

    def test_injection_handling_invalid_input(self):
        """Testa a robustez contra entradas inválidas (Ex: LOG_LEVEL inválido)."""
        os.environ["LOG_LEVEL"] = "CRITICAL" # Inválido
        os.environ["MAX_RETRIES"] = "1"
        
        config = load_config()
        # Deve usar o padrão INFO, não falhar
        self.assertEqual(config["log_level"], "INFO") 
        self.assertEqual(config["max_retries"], 1)
        
        flow = CoreFlow(config["log_level"], config["max_retries"])
        # Validação Funcional: Com retries <= 2, deve imprimir a mensagem padrão
        import io, sys
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        flow.execute()
        sys.stdout = old_stdout
        self.assertIn("Executando com tolerância padrão.", redirected_output.getvalue())


if __name__ == '__main__':
    # Executa os testes e garante saída observável
    unittest.main(argv=['first-arg-is-ignored'], exit=False)