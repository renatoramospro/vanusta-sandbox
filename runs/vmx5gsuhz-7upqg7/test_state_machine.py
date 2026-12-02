from enum import Enum

class PedidoStatus(Enum):
    PENDENTE = "PENDENTE"
    PROCESSANDO = "PROCESSANDO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

class Pedido:
    def __init__(self, id, total=0.0, itens=0):
        self.id = id
        self.status = PedidoStatus.PENDENTE
        self.total_pago = total
        self.itens_processados = itens

    def _check_invariants(self):
        """Verifica as regras de negócio do estado atual."""
        if self.status == PedidoStatus.CONCLUIDO:
            # Invariante: Para ser CONCLUIDO, deve ter valor pago e itens processados
            return self.total_pago > 0 and self.itens_processados > 0
        if self.status == PedidoStatus.PROCESSANDO:
            # Invariante: Não pode ser processando sem ter sido iniciado (total > 0)
            return self.total_pago >= 0
        return True # PENDENTE e CANCELADO não têm invariantes estritas de conclusão

    def process_payment(self):
        """Transição: PENDENTE -> PROCESSANDO (se pagamento for > 0)"""
        if self.status == PedidoStatus.PENDENTE and self.total_pago > 0:
            self.status = PedidoStatus.PROCESSANDO
            return True
        return False

    def complete_order(self):
        """Transição: PROCESSANDO -> CONCLUIDO (somente se invariantes de conclusão forem verdadeiros)"""
        if self.status == PedidoStatus.PROCESSANDO:
            # CORREÇÃO: Verifica os invariantes antes de transicionar
            if self.total_pago > 0 and self.itens_processados > 0:
                self.status = PedidoStatus.CONCLUIDO
                return True
        return False

    def cancel(self):
        """Transição: PENDENTE -> CANCELADO"""
        if self.status == PedidoStatus.PENDENTE:
            self.status = PedidoStatus.CANCELADO
            return True
        return False

def test_successful_flow():
    # Caminho: PENDENTE -> PROCESSANDO -> CONCLUIDO
    pedido = Pedido(1, total=10.0, itens=5)
    
    # 1. Transição 1
    assert pedido.process_payment() == True
    assert pedido.status == PedidoStatus.PROCESSANDO
    
    # 2. Transição 2 (Validação de Invariante ocorre aqui)
    assert pedido.complete_order() == True
    assert pedido.status == PedidoStatus.CONCLUIDO
    
    # Verificação final de invariante no estado final
    assert pedido._check_invariants() == True
    print("TESTE SUCESSO: Fluxo completo e invariantes validados.")

def test_failure_due_to_invariant():
    # Caminho: PENDENTE -> PROCESSANDO (mas sem dados suficientes para CONCLUIR)
    pedido = Pedido(2, total=0.0, itens=0) # Invariante de conclusão falhará
    
    # 1. Transição 1
    assert pedido.process_payment() == False # Não deve transicionar se total_pago=0
    
    # Tentativa de forçar transição (simulando um erro de lógica anterior)
    pedido.status = PedidoStatus.PROCESSANDO 
    
    # 2. Transição 2 (Deve falhar devido à violação de invariante)
    assert pedido.complete_order() == False # CORREÇÃO: Agora retorna False se invariante falhar
    assert pedido.status == PedidoStatus.PROCESSANDO # Não deve mudar para CONCLUIDO
    print("TESTE SUCESSO: Falha detectada por violação de invariante.")

def test_cancellation_path():
    # Caminho: PENDENTE -> CANCELADO
    pedido = Pedido(3, total=10.0, itens=1)
    assert pedido.cancel() == True
    assert pedido.status == PedidoStatus.CANCELADO
    print("TESTE SUCESSO: Caminho de cancelamento validado.")

# Execução dos testes
test_successful_flow()
test_failure_due_to_invariant()
test_cancellation_path()