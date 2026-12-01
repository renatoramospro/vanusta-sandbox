import unittest
import os
import sys
import io
from injector import load_config
from core_flow import CoreFlow

class TestCoreFlowInjection(unittest.TestCase):
    
    def setUp(self):
        # Limpa variáveis de ambiente antes de cada teste
        os.environ.pop("LOG_LEVEL", None)
        os.environ.pop("MAX_RETRIES", None)
        os.environ.pop("API_ENDPOINT", None)

    def test_injection_success_all_set(self):
        # Teste de sucesso com todas as 3 variáveis definidas
        os.environ["LOG_LEVEL"] = "DEBUG"
        os.environ["MAX_RETRIES"] = "5"
        os.environ["API_ENDPOINT"] = "custom_api"
        
        config = load_config()
        self.assertEqual(config["log_level"], "DEBUG")
        self.assertEqual(config["max_retries"], 5)
        self.assertEqual(config["api_endpoint"], "custom_api")

    def test_injection_default_values_when_missing(self):
        # Teste de valores padrão quando ausentes
        config = load_config()
        self.assertEqual(config["log_level"], "INFO")
        self.assertEqual(config["max_retries"], 2)
        self.assertEqual(config["api_endpoint"], "default_api")
        
        flow = CoreFlow(config["log_level"], config["max_retries"])
        
        # Validação Funcional: Com retries <= 2, deve imprimir a mensagem padrão
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        flow.execute()
        sys.stdout = old_stdout
        self.assertIn("Executando com tolerância padrão.", redirected_output.getvalue())

    def test_robustness_empty_and_case_insensitive(self):
        """TESTE ADVERSARIAL: Valida tratamento de string vazia e case-insensitivity."""
        # 1. Teste de string vazia para API_ENDPOINT
        os.environ["API_ENDPOINT"] = ""
        # 2. Teste de case-insensitivity para LOG_LEVEL (entrada 'debug' deve ser normalizada para 'DEBUG')
        os.environ["LOG_LEVEL"] = "debug"
        # 3. Teste de string vazia para MAX_RETRIES (deve cair no padrão 2)
        os.environ["MAX_RETRIES"] = "" 
        
        config = load_config()
    
        # Verificação de robustez: API_ENDPOINT vazio deve usar padrão
        self.assertEqual(config["api_endpoint"], "default_api", "API_ENDPOINT vazio deve usar padrão.")
        # CORREÇÃO: LOG_LEVEL 'debug' deve ser normalizado para 'DEBUG' (comportamento correto do código)
        self.assertEqual(config["log_level"], "DEBUG", "LOG_LEVEL 'debug' deve ser normalizado para DEBUG.")
        # Verificação de robustez: MAX_RETRIES vazio deve usar padrão 2
        self.assertEqual(config["max_retries"], 2, "MAX_RETRIES vazio deve usar padrão 2.")
        
        flow = CoreFlow(config["log_level"], config["max_retries"])
        
        # Validação Funcional: Com retries <= 2, deve imprimir a mensagem padrão
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        flow.execute()
        sys.stdout = old_stdout
        self.assertIn("Executando com tolerância padrão.", redirected_output.getvalue())


if __name__ == '__main__':
    # Executa os testes e garante saída observável
    unittest.main(argv=['first-arg-is-ignored'], exit=False)