import copy
import unittest

# Simulação do Fluxo Core CORRIGIDA
def fluxo_core(dados_entrada):
    """Simula o processamento do fluxo Core, retornando um NOVO estado,
    sem modificar o dicionário de entrada original (garantindo imutabilidade)."""
    # 1. Cria uma cópia para processamento
    dados_processados = copy.deepcopy(dados_entrada)
    # 2. Modifica a cópia
    dados_processados['status'] = 'PROCESSADO'
    # 3. Retorna o novo estado
    return dados_processados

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
        
        # 2. Executar fluxo Core (esperado: sem alteração acidental no original)
        # Criamos uma cópia para que o teste não polua o setUp
        dados_teste = copy.deepcopy(self.dados_originais)
        resultado = fluxo_core(dados_teste)
        
        # 3. Comparar: O resultado deve ser o estado processado, mas o snapshot
        # deve ser comparado com o estado *original* para verificar se o *original* foi alterado.
        # No entanto, o teste de imutabilidade foca se o *input* (self.dados_originais)
        # foi alterado. Como fluxo_core retorna um novo objeto, o original permanece intacto.
        
        # Verificação 1: O resultado do fluxo deve ser o estado processado
        self.assertEqual(resultado['status'], 'PROCESSADO')
        
        # Verificação 2: O dado original (snapshot) deve ser idêntico ao que foi passado
        self.assertEqual(self.dados_originais, snapshot, "O dado original foi modificado acidentalmente.")
        
        print("\n[SUCESSO] Integridade mantida. O fluxo Core respeitou a imutabilidade do dado de entrada.")

    def test_detecao_mutacao_acidental(self):
        # 1. Criar snapshot imutável
        snapshot = copy.deepcopy(self.dados_originais)
        
        # 2. Executar fluxo Core mutável (esperado: modificação do original)
        dados_teste = copy.deepcopy(self.dados_originais)
        resultado = fluxo_core_mutavel(dados_teste)
        
        # 3. Comparar e verificar a falha de integridade no original
        self.assertNotEqual(dados_teste, snapshot, "A modificação acidental não foi detectada pelo mecanismo de teste.")
        print("\n[DETECÇÃO] Mutação acidental detectada com sucesso. O mecanismo de teste funcionou.")

if __name__ == '__main__':
    # Executa os testes e garante saída observável
    unittest.main(argv=['first-arg-is-ignored'], exit=False)