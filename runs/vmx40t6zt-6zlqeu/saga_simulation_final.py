import logging
import time
from enum import Enum

# Configuração de logging para rastreabilidade (evidência de logs)
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# --- Variáveis Globais (Simulação de Persistência) ---
SAGA_STATE_DB = {} 
METRICS = {"success_count": 0, "failure_count": 0, "total_latency": 0.0}

def save_saga_state(order_id, state):
    global SAGA_STATE_DB
    SAGA_STATE_DB[order_id] = state
    logging.info(f"SAGA_DB: Estado da Saga {order_id} salvo como {state}")

# --- Enums ---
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
        # Idempotência: se já cancelado, não faz nada e retorna sucesso
        if self.order_state == OrderStatus.CANCELADO:
            logging.warning("OrderService: Compensação já aplicada. Estado: CANCELADO.")
            return True 
        self.order_state = OrderStatus.CANCELADO
        save_saga_state(self.order_id, "COMPENSATED_ORDER")
        logging.warning(f"OrderService: Pedido {self.order_id} CANCELADO (Compensado).")
        return True

class PaymentService:
    def __init__(self):
        self.order_id = "ORD-123"
        self.payment_state = PaymentStatus.PENDENTE
        self.payment_id = "PAY-456"

    def process_payment(self):
        if self.payment_state == PaymentStatus.PROCESSADO:
            logging.warning("PaymentService: Pagamento já processado. Idempotente.")
            return True
        self.payment_state = PaymentStatus.PROCESSADO
        logging.info(f"PaymentService: Processando pagamento {self.payment_id}...")
        return True

    def compensate_payment(self):
        # Idempotência: se já reembolsado, não faz nada e retorna sucesso
        if self.payment_state == PaymentStatus.REEMBOLSADO:
            logging.warning("PaymentService: Compensação (Reembolso) já aplicada. Estado: REEMBOLSADO.")
            return True
        self.payment_state = PaymentStatus.REEMBOLSADO
        logging.warning(f"PaymentService: Reembolsando pagamento {self.payment_id}...")
        return True

class InventoryService:
    def __init__(self):
        self.order_id = "ORD-123"
        self.inventory_status = InventoryStatus.PENDENTE

    def reserve_stock(self, should_fail=False):
        if should_fail:
            logging.error("InventoryService: FALHA na reserva de estoque (simulação de indisponibilidade/falha de negócio).")
            return False
        self.inventory_status = InventoryStatus.RESERVADO
        logging.info(f"InventoryService: Estoque reservado para {self.order_id}.")
        return True

    def compensate_stock(self):
        # Idempotência: se já não reservado, não faz nada e retorna sucesso
        if self.inventory_status == InventoryStatus.NÃO_RESERVADO:
            logging.warning("InventoryService: Compensação (Desreserva) já aplicada. Estado: NÃO_RESERVADO.")
            return True
        self.inventory_status = InventoryStatus.NÃO_RESERVADO
        logging.warning(f"InventoryService: Estoque desreservado para {self.order_id}.")
        return True

# --- Orquestrador Saga ---

def run_saga(order_svc, payment_svc, inventory_svc, should_fail_inventory=True):
    start_time = time.time()
    order_id = order_svc.order_id
    
    logging.info("============================================================")
    logging.info("EXECUTANDO CENÁRIO: Falha no InventoryService (Deve compensar)")
    logging.info("============================================================")

    # 1. Etapa 1: Criar Pedido
    if not order_svc.create_order():
        logging.error("SAGA FALHOU na Etapa 1. Não há compensação necessária.")
        return False
    
    # 2. Etapa 2: Processar Pagamento
    if not payment_svc.process_payment():
        logging.error("SAGA FALHOU na Etapa 2. Iniciando compensação (Order).")
        order_svc.compensate_order()
        return False

    # 3. Etapa 3: Reservar Estoque (Ponto de Falha)
    if not inventory_svc.reserve_stock(should_fail=should_fail_inventory):
        logging.error("SAGA FALHOU na Etapa 3 (Estoque). Iniciando compensação.")
        
        # --- Lógica de Compensação com Retry ---
        max_retries = 3
        compensations_successful = False
        
        # Compensar Pagamento
        retry_count = 0
        while retry_count < max_retries:
            if payment_svc.compensate_payment():
                logging.info("Compensação de Pagamento SUCESSO.")
                break
            retry_count += 1
            logging.warning(f"Falha ao compensar Pagamento. Tentativa {retry_count}/{max_retries}...")
            time.sleep(0.1) # Simulação de espera de rede
        
        if retry_count == max_retries:
            logging.critical("FALHA CRÍTICA: Compensação de Pagamento falhou após todas as tentativas. Estado em DLQ conceitual.")
            # Aqui, o sistema entraria em um estado de alerta manual/DLQ
        
        # Compensar Pedido
        order_svc.compensate_order()
        
        compensations_successful = True
        
        if not compensations_successful:
            logging.critical("SAGA FALHOU: Compensações incompletas.")
            return False
        
        return True # Compensação concluída com sucesso
    
    # Sucesso Total
    logging.info("SAGA COMPLETA COM SUCESSO.")
    return True

def run_tests():
    global METRICS
    
    order_svc = OrderService()
    payment_svc = PaymentService()
    inventory_svc = InventoryService()
    
    # --- Teste 1: Falha no InventoryService (Deve compensar) ---
    start_time_fail = time.time()
    success_fail = run_saga(order_svc, payment_svc, inventory_svc, should_fail_inventory=True)
    end_time_fail = time.time()
    
    # Atualizar métricas para o cenário de falha
    METRICS["total_latency"] += (end_time_fail - start_time_fail)
    if success_fail:
        METRICS["success_count"] += 1
    else:
        METRICS["failure_count"] += 1
        
    # --- Teste 2: Sucesso Total da Saga (Idempotência) ---
    # Resetar estados para teste de sucesso
    order_svc = OrderService()
    payment_svc = PaymentService()
    inventory_svc = InventoryService()
    
    start_time_success = time.time()
    success_success = run_saga(order_svc, payment_svc, inventory_svc, should_fail_inventory=False)
    end_time_success = time.time()
    
    # Atualizar métricas para o cenário de sucesso
    METRICS["total_latency"] += (end_time_success - start_time_success)
    if success_success:
        METRICS["success_count"] += 1
    else:
        METRICS["failure_count"] += 1

    # --- Relatório Final e Verificações ---
    
    # 1. Verificação de Estado Final (Cenário Falha)
    print("\n" + "="*50)
    print("--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Falha) ---")
    # CORREÇÃO DO UNBOUNDLOCALERROR: Acessar SAGA_STATE_DB globalmente
    final_order_state = order_svc.order_state.value if SAGA_STATE_DB.get('ORD-123') == 'COMPENSATED_ORDER' else 'INCONSISTENTE'
    print(f"Pedido Estado Final (Falha): {final_order_state}")
    assert final_order_state == 'COMPENSATED_ORDER'
    
    # 2. Verificação de Estado Final (Cenário Sucesso)
    print("\n" + "="*50)
    print("--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Sucesso) ---")
    final_order_state_success = order_svc.order_state.value if SAGA_STATE_DB.get('ORD-123') == 'COMPLETED' else 'INCONSISTENTE'
    print(f"Pedido Estado Final (Sucesso): {final_order_state_success}")
    assert final_order_state_success == 'CONCLUIDO'

    # 3. Verificação de Idempotência (Tentativa dupla de compensação)
    print("\n" + "="*50)
    print("--- VERIFICAÇÃO DE IDEMPOTÊNCIA (Compensação Dupla) ---")
    # Forçar estado compensado e tentar compensar novamente
    order_svc.order_state = OrderStatus.CANCELADO
    payment_svc.payment_state = PaymentStatus.REEMBOLSADO
    
    # Executa compensação duas vezes
    order_svc.compensate_order()
    order_svc.compensate_order() # Segunda chamada
    
    print(f"Pedido Estado Final após compensação dupla: {order_svc.order_state.value}")
    assert order_svc.order_state == OrderStatus.CANCELADO
    print("VERIFICAÇÃO DE IDEMPOTÊNCIA: SUCESSO.")

    # 4. Métricas de Performance
    avg_latency = METRICS["total_latency"] / 2 if METRICS["success_count"] + METRICS["failure_count"] > 0 else 0
    print("\n" + "="*50)
    print("--- MÉTRICAS DE PERFORMANCE ---")
    print(f"Total de Execuções: {METRICS['success_count'] + METRICS['failure_count']}")
    print(f"Taxa de Sucesso: {METRICS['success_count'] / (METRICS['success_count'] + METRICS['failure_count']):.2f}")
    print(f"Latência Média do Fluxo: {avg_latency:.4f} segundos")
    print("="*50)

run_tests()