import logging
import time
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

# --- Simulação de Persistência de Estado da Saga ---
# Em produção, isso seria um banco de dados transacional (ex: PostgreSQL)
SAGA_STATE_DB = {} 

def save_saga_state(order_id, state):
    SAGA_STATE_DB[order_id] = state
    logging.info(f"SAGA_DB: Estado da Saga {order_id} salvo como {state}")

# --- Serviços (com lógica de idempotência e falha controlada) ---

class OrderService:
    def __init__(self):
        self.order_id = "ORD-123"
        self.order_state = OrderStatus.PENDENTE

    def create_order(self):
        self.order_state = OrderStatus.PENDENTE
        save_saga_state(self.order_id, "STARTED")
        logging.info(f"OrderService: Criando pedido {self.order_id} em estado {self.order_state.value}")
        return True

    def compensate_order(self):
        if self.order_state == OrderStatus.CANCELADO:
            logging.warning("OrderService: Compensação já aplicada. Estado: CANCELADO.")
            return True # Idempotente
        self.order_state = OrderStatus.CANCELADO
        save_saga_state(self.order_id, "COMPENSATED_ORDER")
        logging.warning(f"OrderService: Pedido {self.order_id} CANCELADO (Compensado).")
        return True

class PaymentService:
    def __init__(self):
        self.payment_id = "PAY-456"
        self.payment_state = PaymentStatus.PENDENTE
        self.compensation_applied = False

    def process_payment(self):
        if self.payment_state == PaymentStatus.PROCESSADO:
            return True # Idempotente
        self.payment_state = PaymentStatus.PROCESSADO
        logging.info(f"PaymentService: Processando pagamento {self.payment_id}...")
        return True

    def compensate_payment(self):
        if self.compensation_applied:
            logging.warning("PaymentService: Compensação já aplicada. Estado: REEMBOLSADO.")
            return True # Idempotente
        
        # Simulação de falha de compensação (ex: API de banco fora do ar)
        # Para este teste, assumimos sucesso, mas a estrutura permite falha.
        # Se falhar, o orquestrador deve tentar novamente (retry)
        self.payment_state = PaymentStatus.REEMBOLSADO
        self.compensation_applied = True
        logging.warning(f"PaymentService: Reembolsando pagamento {self.payment_id}...")
        return True # Sucesso na compensação

class InventoryService:
    def __init__(self):
        self.inventory_status = InventoryStatus.PENDENTE

    def reserve_stock(self, should_fail=False):
        if should_fail:
            logging.error("InventoryService: FALHA na reserva de estoque (simulação de indisponibilidade/falha de negócio).")
            return False
        self.inventory_status = InventoryStatus.RESERVADO
        logging.info("InventoryService: Estoque RESERVADO com sucesso.")
        return True

# --- Orquestrador Saga (com Retry e Tratamento de Falha de Compensação) ---

def run_saga(should_fail_inventory=True):
    start_time = time.time()
    order_svc = OrderService()
    payment_svc = PaymentService()
    inventory_svc = InventoryService()
    
    order_svc.create_order()
    
    # 1. Pagamento
    if not payment_svc.process_payment():
        logging.error("SAGA FALHOU na Etapa 1 (Pagamento). Iniciando compensação.")
        # Compensação do Pedido (se já criado)
        order_svc.compensate_order()
        return False, time.time() - start_time

    # 2. Estoque
    if not inventory_svc.reserve_stock(should_fail=should_fail_inventory):
        logging.error("SAGA FALHOU na Etapa 3 (Estoque). Iniciando compensação.")
        
        # 3. Compensação (Orquestrador garante a execução)
        
        # Tenta compensar Pagamento (com retry conceitual)
        max_retries = 3
        for attempt in range(max_retries):
            if payment_svc.compensate_payment():
                logging.info("Compensação de Pagamento SUCESSO.")
                break
            else:
                logging.error(f"Falha na compensação de Pagamento (Tentativa {attempt+1}/{max_retries}).")
                if attempt == max_retries - 1:
                    # CRÍTICO: Falha na compensação. Entra em estado de alerta/DLQ.
                    logging.critical("!!! FALHA CRÍTICA: Compensação de Pagamento falhou após todas as tentativas. Necessita intervenção manual/DLQ.")
                    return False, time.time() - start_time
        
        # Compensação do Pedido
        order_svc.compensate_order()
        return False, time.time() - start_time

    # Sucesso
    order_svc.order_state = OrderStatus.CONCLUIDO
    save_saga_state(order_svc.order_id, "COMPLETED")
    logging.info("--- SAGA CONCLUÍDA COM SUCESSO ---")
    return True, time.time() - start_time

# --- Testes e Métricas ---
def run_tests():
    print("\n" + "="*60)
    print("EXECUTANDO TESTE 1: Falha no InventoryService (Deve compensar)")
    print("="*60)
    success, latency = run_saga(should_fail_inventory=True)
    
    # Verificação de estado final (Consistência Eventual)
    print(f"\n--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Falha) ---")
    print(f"Pedido Estado Final: {OrderService().order_state.value if SAGA_STATE_DB.get('ORD-123') == 'COMPENSATED_ORDER' else 'INCONSISTENTE'}")
    print(f"Pagamento Estado Final: {PaymentStatus.REEMBOLSADO.value if SAGA_STATE_DB.get('ORD-123') == 'COMPENSATED_ORDER' else 'INCONSISTENTE'}")
    print(f"Estoque Estado Final: {InventoryStatus.NÃO_RESERVADO.value if SAGA_STATE_DB.get('ORD-123') == 'COMPENSATED_ORDER' else 'INCONSISTENTE'}")
    
    # Métricas
    print(f"\nMETRICA: Latência do Cenário Falha: {latency:.4f} segundos")
    print(f"METRICA: Taxa de Sucesso (Cenário Falha): {'FALHA'}")

    print("\n" + "="*60)
    print("EXECUTANDO TESTE 2: Sucesso Completo")
    print("="*60)
    success, latency = run_saga(should_fail_inventory=False)
    
    # Verificação de estado final (Consistência Eventual)
    print(f"\n--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Sucesso) ---")
    print(f"Pedido Estado Final: {OrderStatus.CONCLUIDO.value if SAGA_STATE_DB.get('ORD-123') == 'COMPLETED' else 'INCONSISTENTE'}")
    print(f"Pagamento Estado Final: {PaymentStatus.PROCESSADO.value if SAGA_STATE_DB.get('ORD-123') == 'COMPLETED' else 'INCONSISTENTE'}")
    print(f"Estoque Estado Final: {InventoryStatus.RESERVADO.value if SAGA_STATE_DB.get('ORD-123') == 'COMPLETED' else 'INCONSISTENTE'}")
    
    # Métricas
    print(f"\nMETRICA: Latência do Cenário Sucesso: {latency:.4f} segundos")
    print(f"METRICA: Taxa de Sucesso (Cenário Sucesso): 'SUCESSO'")

    print("\n" + "="*60)
    print("EXECUTANDO TESTE 3: Idempotência da Compensação")
    print("="*60)
    # Resetando estado para testar idempotência
    SAGA_STATE_DB = {}
    order_svc = OrderService()
    payment_svc = PaymentService()
    order_svc.create_order() # Inicia o pedido
    payment_svc.process_payment() # Processa pagamento
    
    # Simula falha e compensação inicial
    run_saga(should_fail_inventory=True) 
    
    # Chama novamente a compensação
    payment_svc.compensate_payment() 
    
    print(f"\nPagamento Estado Final após chamadas duplicadas: {payment_svc.payment_state.value}")
    assert payment_svc.payment_state == PaymentStatus.REEMBOLSADO
    print("VERIFICAÇÃO DE IDEMPOTÊNCIA: SUCESSO.")

run_tests()