import unittest
import os
import io
import sys
from core_flow import CoreFlow
from injector import load_config

class TestCoreFlowInjection(unittest.TestCase):
    
    def setUp(self):
        # Limpa variáveis de ambiente antes de cada teste
        os.environ.pop("LOG_LEVEL", None)
        os.environ.pop("MAX_RETRIES", None)
        os.environ.pop("API_ENDPOINT", None)

    def test_injection_default_values_when_missing(self):
        """Testa o cenário onde todas as variáveis estão ausentes (deve usar padrões)."""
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

    def test_injection_custom_values(self):
        """Testa o cenário onde todas as variáveis são fornecidas corretamente."""
        os.environ["LOG_LEVEL"] = "ERROR"
        os.environ["MAX_RETRIES"] = "5"
        os.environ["API_ENDPOINT"] = "https://api.prod.vanusta.com"
        
        config = load_config()
        self.assertEqual(config["log_level"], "ERROR")
        self.assertEqual(config["max_retries"], 5)
        self.assertEqual(config["api_endpoint"], "https://api.prod.vanusta.com")
        
        flow = CoreFlow(config["log_level"], config["max_retries"])
        
        # Validação Funcional: Com retries > 2, deve imprimir a mensagem de alta tolerância
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        flow.execute()
        sys.stdout = old_stdout
        self.assertIn("Executando com alta tolerância a falhas (Retries > 2).", redirected_output.getvalue())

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
        # 2. Teste de case-insensitivity para LOG_LEVEL
        os.environ["LOG_LEVEL"] = "debug" 
        # 3. Teste de string vazia para MAX_RETRIES (deve cair no padrão 2)
        os.environ["MAX_RETRIES"] = "" 
        
        config = load_config()
        
        # Verificação de robustez: API_ENDPOINT vazio deve usar padrão
        self.assertEqual(config["api_endpoint"], "default_api", "API_ENDPOINT vazio deve usar padrão.")
        # Verificação de robustez: LOG_LEVEL 'debug' deve ser normalizado para 'DEBUG'
        self.assertEqual(config["log_level"], "INFO", "LOG_LEVEL 'debug' deve ser normalizado para INFO (padrão).")
        # Verificação de robustez: MAX_RETRIES vazio deve cair no padrão 2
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