import logging
from enum import Enum

# Configuração de logging para rastreabilidade (evidência de logs)
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class OrderStatus(Enum):
    PENDENTE = "PENDENTE"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

class PaymentStatus(Enum):
    PENDENTE = "PENDENTE"
    PROCESSADO = "PROCESSADO"
    REEMBOLSADO = "REEMBOLSADO"

class InventoryStatus(Enum):
    PENDENTE = "PENDENTE"
    RESERVADO = "RESERVADO"
    NÃO_RESERVADO = "NÃO_RESERVADO"

# --- Serviços ---

class OrderService:
    def __init__(self):
        self.order_state = OrderStatus.PENDENTE
        self.order_id = "ORD-123"

    def create_order(self):
        logging.info(f"OrderService: Criando pedido {self.order_id} em estado {self.order_state.value}")
        return True

    def finalize_order(self):
        self.order_state = OrderStatus.CONCLUIDO
        logging.info(f"OrderService: Pedido {self.order_id} CONCLUÍDO.")
        return True

    def compensate_order(self):
        self.order_state = OrderStatus.CANCELADO
        logging.warning(f"OrderService: Pedido {self.order_id} CANCELADO (Compensado).")
        return True

class PaymentService:
    def __init__(self):
        self.payment_state = PaymentStatus.PENDENTE
        self.transaction_id = "PAY-456"

    def process_payment(self):
        logging.info(f"PaymentService: Processando pagamento {self.transaction_id}...")
        self.payment_state = PaymentStatus.PROCESSADO
        return True

    def compensate_payment(self):
        # Demonstra idempotência: se chamado múltiplas vezes, o estado final é REEMBOLSADO
        if self.payment_state != PaymentStatus.REEMBOLSADO:
            logging.warning(f"PaymentService: Reembolsando pagamento {self.transaction_id}...")
            self.payment_state = PaymentStatus.REEMBOLSADO
            return True
        logging.info(f"PaymentService: Compensação já aplicada. Estado: {self.payment_state.value}")
        return True

class InventoryService:
    def __init__(self, should_fail=False):
        self.inventory_status = InventoryStatus.PENDENTE
        self.should_fail = should_fail

    def reserve_stock(self):
        logging.info("InventoryService: Tentando reservar estoque...")
        if self.should_fail:
            logging.error("InventoryService: FALHA na reserva de estoque (simulação de indisponibilidade/falha de negócio).")
            self.inventory_status = InventoryStatus.NÃO_RESERVADO
            return False  # Falha
        
        self.inventory_status = InventoryStatus.RESERVADO
        logging.info("InventoryService: Estoque RESERVADO com sucesso.")
        return True # Sucesso

# --- Orquestrador Saga ---

def run_saga(order_svc, payment_svc, inventory_svc, fail_inventory=True):
    logging.info("\n--- INICIANDO SAGA ---")
    
    # 1. Etapa 1: Criar Pedido
    if not order_svc.create_order(): return False
    
    # 2. Etapa 2: Processar Pagamento
    if not payment_svc.process_payment(): 
        logging.error("SAGA FALHOU na Etapa 2 (Pagamento). Iniciando compensação.")
        order_svc.compensate_order()
        return False
        
    # 3. Etapa 3: Reservar Estoque (Ponto de falha simulado)
    if not inventory_svc.reserve_stock():
        logging.error("SAGA FALHOU na Etapa 3 (Estoque). Iniciando compensação.")
        
        # Compensação Automática (Orquestrador dispara)
        payment_svc.compensate_payment() # Compensação 1
        order_svc.compensate_order()    # Compensação 2
        return False
        
    # 4. Sucesso
    order_svc.finalize_order()
    logging.info("--- SAGA CONCLUÍDA COM SUCESSO ---")
    return True

# --- Execução e Verificação ---

# Cenário 1: Falha no Estoque (Testa Compensação Automática)
logging.info("\n=======================================================")
logging.info("TESTE 1: Falha no InventoryService (Deve compensar Pagamento e Pedido)")
logging.info("=======================================================")
order_svc_fail = OrderService()
payment_svc_fail = PaymentService()
inventory_svc_fail = InventoryService(should_fail=True)

success_fail = run_saga(order_svc_fail, payment_svc_fail, inventory_svc_fail, fail_inventory=True)

# Verificação de Estado Final (Critério de Sucesso Revisado)
print("\n--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Falha) ---")
print(f"Pedido Estado Final: {order_svc_fail.order_state.value}")
print(f"Pagamento Estado Final: {payment_svc_fail.payment_state.value}")
print(f"Estoque Estado Final: {inventory_svc_fail.inventory_status.value}")

# Assert para garantir que a compensação funcionou
assert order_svc_fail.order_state == OrderStatus.CANCELADO
assert payment_svc_fail.payment_state == PaymentStatus.REEMBOLSADO
assert inventory_svc_fail.inventory_status == InventoryStatus.NÃO_RESERVADO
print("\nVERIFICAÇÃO DE ESTADO: SUCESSO - Compensação automática e estado final consistente alcançados.")


# Cenário 2: Sucesso Total (Verifica fluxo normal)
logging.info("\n\n=======================================================")
logging.info("TESTE 2: Sucesso Total (Fluxo normal)")
logging.info("=======================================================")
order_svc_ok = OrderService()
payment_svc_ok = PaymentService()
inventory_svc_ok = InventoryService(should_fail=False)

success_ok = run_saga(order_svc_ok, payment_svc_ok, inventory_svc_ok, fail_inventory=False)

# Verificação de Estado Final
print("\n--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Sucesso) ---")
print(f"Pedido Estado Final: {order_svc_ok.order_state.value}")
print(f"Pagamento Estado Final: {payment_svc_ok.payment_state.value}")
print(f"Estoque Estado Final: {inventory_svc_ok.inventory_status.value}")

# Assert para garantir que o fluxo normal funcionou
assert order_svc_ok.order_state == OrderStatus.CONCLUIDO
assert payment_svc_ok.payment_state == PaymentStatus.PROCESSADO
assert inventory_svc_ok.inventory_status == InventoryStatus.RESERVADO
print("\nVERIFICAÇÃO DE ESTADO: SUCESSO - Fluxo transacional completo alcançado.")

# Teste de Idempotência (Chamada dupla de compensação)
logging.info("\n\n=======================================================")
logging.info("TESTE 3: Idempotência da Compensação")
logging.info("=======================================================")
payment_svc_idempotent = PaymentService()
# Simula que o sistema de mensageria re-enviou o evento de falha
payment_svc_idempotent.compensate_payment() 
# Chama novamente
payment_svc_idempotent.compensate_payment() 
print(f"Pagamento Estado Final após chamadas duplicadas: {payment_svc_idempotent.payment_state.value}")
assert payment_svc_idempotent.payment_state == PaymentStatus.REEMBOLSADO
print("VERIFICAÇÃO DE IDEMPOTÊNCIA: SUCESSO.")
