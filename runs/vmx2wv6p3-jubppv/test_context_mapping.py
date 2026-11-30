import unittest

# Simulação dos Bounded Contexts e Contratos
class EstoqueModel:
    """Modelo interno de Estoque (Supplier)"""
    def check_availability(self, sku, qty):
        # Lógica complexa de estoque
        return qty <= 10

class VendasModel:
    """Modelo interno de Vendas (Customer)"""
    def __init__(self, estoque_service):
        # Vendas depende de uma interface, não da implementação direta
        self.estoque_service = estoque_service
        self.acl = self._create_acl()

    def _create_acl(self):
        """ACL: Traduz termos de Estoque para Vendas"""
        return lambda sku, qty: self.estoque_service.check_availability(sku, qty)

    def process_order(self, product_id, quantity):
        # Vendas usa a ACL, não o modelo bruto de Estoque
        is_available = self.acl(product_id, quantity)
        if is_available:
            return "Pedido processado com sucesso (Contrato respeitado)"
        return "Indisponível"

class TestFitness(unittest.TestCase):
    def test_anti_coupling_via_contract(self):
        # 1. Setup: Injeção de dependência controlada
        estoque = EstoqueModel()
        vendas = VendasModel(estoque)

        # 2. Execução: Testar o fluxo através da ACL
        result = vendas.process_order("P123", 5)

        # 3. Verificação: O resultado deve ser baseado no contrato, não em acoplamento direto
        self.assertEqual(result, "Pedido processado com sucesso (Contrato respeitado)")

    def test_anti_corruption_layer_functionality(self):
        # Teste específico da ACL: garantir que a tradução ocorre
        estoque = EstoqueModel()
        vendas = VendasModel(estoque)
        # Se a ACL falhasse, Vendas tentaria usar 'SKU' diretamente, mas ela usa a interface.
        result = vendas.process_order("P123", 5)
        self.assertIn("Contrato respeitado", result)

if __name__ == '__main__':
    # Executa os testes e garante saída observável
    unittest.main(argv=['first-arg-is-ignored'], exit=False)