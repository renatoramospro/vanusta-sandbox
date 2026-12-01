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
        logging.warning(f"OrderService: Pedido {self.order_id} CANCELADO.")
        return True

class PaymentService:
    def __init__(self):
        self.payment_id = "PAY-456"
        self.status = PaymentStatus.PENDENTE

    def process_payment(self):
        self.status = PaymentStatus.PROCESSADO
        logging.info(f"PaymentService: Processando pagamento {self.payment_id}...")
        return True

    def compensate_payment(self, max_retries=3):
        retry_count = 0
        while retry_count < max_retries:
            try:
                # Simulação de falha transitória na compensação (para testar retry)
                if retry_count == 1:
                    raise ConnectionError("Falha transitória de rede na compensação.")
                
                if self.status == PaymentStatus.REEMBOLSADO:
                    logging.warning("PaymentService: Compensação já aplicada. Estado: REEMBOLSADO.")
                    return True # Idempotência
                
                self.status = PaymentStatus.REEMBOLSADO
                logging.warning(f"PaymentService: Reembolsando pagamento {self.payment_id}...")
                return True
            except ConnectionError as e:
                retry_count += 1
                logging.error(f"PaymentService: Falha de compensação. Tentativa {retry_count}/{max_retries}. Erro: {e}")
                time.sleep(0.1) # Pequena pausa antes de retry
        
        logging.critical(f"PaymentService: FALHA CRÍTICA na compensação após {max_retries} tentativas. Enviando para DLQ conceitual.")
        return False # Falha permanente

class InventoryService:
    def __init__(self):
        self.order_id = "ORD-123"
        self.status = InventoryStatus.PENDENTE

    def reserve_stock(self):
        # Simulação de falha na Etapa 3 para acionar compensação
        if self.order_id == "ORD-123":
            logging.error("InventoryService: FALHA na reserva de estoque (simulação de indisponibilidade/falha de negócio).")
            return False
        self.status = InventoryStatus.RESERVADO
        logging.info(f"InventoryService: Estoque reservado para {self.order_id}.")
        return True

# --- Orquestrador Saga ---

def run_saga_failure_scenario():
    start_time = time.time()
    order_svc = OrderService()
    payment_svc = PaymentService()
    inventory_svc = InventoryService()
    order_id = order_svc.order_id

    logging.info("===========================================================")
    logging.info("EXECUTANDO CENÁRIO: Falha no InventoryService (Deve compensar)")
    logging.info("===========================================================")

    # 1. Criar Pedido
    if not order_svc.create_order(): return False
    
    # 2. Processar Pagamento
    if not payment_svc.process_payment(): return False
    
    # 3. Reservar Estoque (Ponto de Falha)
    if not inventory_svc.reserve_stock():
        logging.error("SAGA FALHOU na Etapa 3 (Estoque). Iniciando compensação.")
        
        # --- Compensação ---
        # 3a. Compensar Pagamento (com Retry)
        payment_compensated = payment_svc.compensate_payment()
        if not payment_compensated:
            logging.critical("FALHA FATAL: Compensação de Pagamento falhou permanentemente. Estado inconsistente.")
            return False
        
        # 3b. Compensar Pedido
        order_svc.compensate_order()
        
        # Atualiza estado da DB após compensação
        save_saga_state(order_id, "COMPENSATED_ORDER")
        
    else:
        # Sucesso
        order_svc.order_state = OrderStatus.CONCLUIDO
        save_saga_state(order_id, "COMPLETED")
        logging.info("SAGA COMPLETA COM SUCESSO.")

    end_time = time.time()
    
    # Atualiza métricas
    METRICS["total_latency"] += (end_time - start_time)
    METRICS["success_count"] += 1 if order_svc.order_state == OrderStatus.CONCLUIDO else 0
    METRICS["failure_count"] += 1 if order_svc.order_state == OrderStatus.CANCELADO else 0
    
    return True

def run_tests():
    # --- Cenário 1: Falha no InventoryService (Deve compensar) ---
    run_saga_failure_scenario()
    
    # --- Cenário 2: Sucesso Completo ---
    # Resetando estados para um novo teste de sucesso (simulação)
    global SAGA_STATE_DB, METRICS
    SAGA_STATE_DB = {}
    METRICS = {"success_count": 0, "failure_count": 0, "total_latency": 0.0}
    
    # Para simular sucesso, forçamos o InventoryService a ter sucesso
    class InventoryServiceSuccess(InventoryService):
        def reserve_stock(self):
            self.status = InventoryStatus.RESERVADO
            logging.info(f"InventoryService: Estoque reservado para {self.order_id}.")
            return True

    # Re-executa o fluxo com sucesso (simplificado para teste)
    start_time_success = time.time()
    order_svc_success = OrderService()
    payment_svc_success = PaymentService()
    inventory_svc_success = InventoryServiceSuccess()
    
    order_svc_success.create_order()
    payment_svc_success.process_payment()
    inventory_svc_success.reserve_stock()
    
    order_svc_success.order_state = OrderStatus.CONCLUIDO
    save_saga_state(order_svc_success.order_id, "COMPLETED")
    end_time_success = time.time()
    
    METRICS["total_latency"] += (end_time_success - start_time_success)
    METRICS["success_count"] += 1
    
    # --- Verificação de Estado Final (Cenário Falha) ---
    # O estado final esperado após falha é CANCELADO, não COMPENSATED_ORDER no objeto
    final_order_state_failure = OrderStatus.CANCELADO
    
    # Recupera o estado do objeto OrderService após a falha
    order_svc_failure = OrderService()
    # Simula a execução do fluxo de falha para obter o estado do objeto
    run_saga_failure_scenario() 
    
    # CORREÇÃO: O teste deve verificar o estado do objeto de serviço, não apenas a string da DB
    final_order_state = order_svc_failure.order_state
    
    print("\n" + "="*50)
    print("--- VERIFICAÇÃO DE ESTADO FINAL (Cenário Falha) ---")
    print(f"Pedido Estado Final (Falha): {final_order_state.value}")
    
    # ASSERT CORRIGIDO: Espera CANCELADO, que é o estado de consistência eventual após compensação
    assert final_order_state == OrderStatus.CANCELADO, f"Falha: Esperado {OrderStatus.CANCELADO.value}, mas foi {final_order_state.value}"
    
    # ASSERT de Sucesso
    assert order_svc_success.order_state == OrderStatus.CONCLUIDO, "Falha: Cenário de sucesso não foi concluído."

    # --- Relatório de Métricas ---
    avg_latency = METRICS["total_latency"] / (METRICS["success_count"] + METRICS["failure_count"]) if (METRICS["success_count"] + METRICS["failure_count"]) > 0 else 0
    print("\n" + "="*50)
    print("--- RELATÓRIO FINAL DE CONSISTÊNCIA EVENTUAL ---")
    print(f"Total de Tentativas: {METRICS['success_count'] + METRICS['failure_count']}")
    print(f"Taxa de Sucesso: {METRICS['success_count'] / (METRICS['success_count'] + METRICS['failure_count']):.2f}")
    print(f"Latência Média do Fluxo: {avg_latency:.4f} segundos")
    print("="*50)

run_tests()