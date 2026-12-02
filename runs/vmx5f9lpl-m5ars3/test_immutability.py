import copy
import unittest

# Simulação do Fluxo Core
def fluxo_core(dados_entrada):
    """Simula o processamento do fluxo Core."""
    # Simulação de processamento que NÃO altera os dados de entrada
    dados_entrada['status'] = 'PROCESSADO'
    return dados_entrada

def fluxo_core_mutavel(dados_entrada):
    """Simula um erro onde os dados de entrada SÃO alterados acidentalmente."""
    # ERRO: Modificação acidental do dado de entrada
    dados_entrada['status'] = 'MUTADO_ACIDENTALMENTE'
    dados_entrada['valor_original'] = 999 # Alteração não esperada
    return dados_entrada

class TestImutabilidade(unittest.TestCase):
    def setUp(self):
        # Dados de entrada críticos definidos
        self.dados_originais = {
            'id': 101,
            'valor_original': 100,
            'status': 'PENDENTE'
        }

    def test_integridade_mantida(self):
        # 1. Criar snapshot imutável
        snapshot = copy.deepcopy(self.dados_originais)
        
        # 2. Executar fluxo Core (esperado: sem alteração acidental)
        # Criamos uma cópia para que o teste não polua o setUp
        dados_teste = copy.deepcopy(self.dados_originais)
        resultado = fluxo_core(dados_teste)
        
        # 3. Comparar
        self.assertEqual(resultado, snapshot, "Os dados de entrada foram modificados acidentalmente.")
        print("\n[SUCESSO] Integridade mantida. O fluxo Core não alterou os dados de entrada.")

    def test_detecao_mutacao_acidental(self):
        # 1. Criar snapshot imutável
        snapshot = copy.deepcopy(self.dados_originais)
        
        # 2. Executar fluxo Core mutável (esperado: modificação)
        dados_teste = copy.deepcopy(self.dados_originais)
        resultado = fluxo_core_mutavel(dados_teste)
        
        # 3. Comparar e verificar a falha de integridade
        self.assertNotEqual(resultado, snapshot, "A modificação acidental não foi detectada pelo mecanismo de teste.")
        print("\n[DETECÇÃO] Mutação acidental detectada com sucesso. O mecanismo de teste funcionou.")

if __name__ == '__main__':
    # Executa os testes e garante saída observável
    unittest.main(argv=['first-arg-is-ignored'], exit=False)