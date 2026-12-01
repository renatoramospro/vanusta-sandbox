import asyncio
import logging
import uuid
from contextvars import ContextVar

# Configuração de logging para observabilidade
# Nota: O formatador precisa ser capaz de acessar a variável de contexto.
# Em Python, isso é feito injetando o ContextVar no logger, ou usando um Formatter customizado.
# Para simplicidade e reprodutibilidade, vamos garantir que o logger use o contexto.
class ContextFilter(logging.Filter):
    def filter(self, record):
        record.correlation_id = context_var.get()
        return True

context_var = ContextVar('correlation_id', default=None)

# Configuração de logging ajustada para usar o filtro
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(correlation_id)s - %(message)s')
logger = logging.getLogger()
logger.addFilter(ContextFilter())


async def process_async_stage():
    """Simula um estágio assíncrono que DEVE herdar o contexto."""
    cid = context_var.get()
    if cid is None:
        logging.error("FALHA DE PROPAGAÇÃO: Contexto ausente no estágio assíncrono.")
        return False
    
    logging.info("Processamento assíncrono concluído com sucesso.")
    return True

def process_sync_stage():
    """Simula um estágio síncrono."""
    cid = context_var.get()
    if cid is None:
        logging.error("FALHA DE PROPAGAÇÃO: Contexto ausente no estágio síncrono.")
        return False
    
    logging.info("Processamento síncrono concluído com sucesso.")
    return True

async def run_flow(initial_cid: str):
    """Executa o fluxo ponta a ponta, gerenciando o contexto."""
    # 1. Injeção do Contexto no início do fluxo
    token = context_var.set(initial_cid)
    
    try:
        # 2. Estágio Síncrono
        sync_success = process_sync_stage()
        
        # 3. Estágio Assíncrono (Propagação via ContextVar)
        async_success = await process_async_stage()
        
        return sync_success and async_success
    finally:
        # 4. Limpeza do Contexto
        context_var.reset(token)

if __name__ == "__main__":
    # Geração do ID inicial
    initial_id = str(uuid.uuid4())
    print(f"--- INICIANDO FLUXO COM CORRELATION ID: {initial_id} ---")
    
    # Execução do fluxo
    try:
        success = asyncio.run(run_flow(initial_id))
        
        if success:
            print("\n✅ SUCESSO: O Correlation ID foi propagado consistentemente em estágios síncronos e assíncronos.")
        else:
            print("\n❌ FALHA: Um ou mais estágios falharam ao encontrar o Contexto.")

    except Exception as e:
        print(f"\n🚨 ERRO INESPERADO DURANTE A EXECUÇÃO: {e}")