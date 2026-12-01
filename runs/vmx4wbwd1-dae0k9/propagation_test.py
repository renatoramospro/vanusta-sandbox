import asyncio
import logging
import uuid
from contextvars import ContextVar

# Configuração de logging para observabilidade
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(correlation_id)s - %(message)s')

# 1. Mecanismo de Propagação: Usando ContextVar para contexto assíncrono
# ContextVar é o análogo moderno e correto para ThreadLocal em ambientes async.
correlation_id_var = ContextVar('correlation_id', default=None)

def get_correlation_id():
    """Retorna o ID do contexto atual."""
    return correlation_id_var.get()

async def process_async_stage():
    """Simula um estágio assíncrono que DEVE herdar o contexto."""
    cid = get_correlation_id()
    if cid is None:
        logging.error("FALHA DE PROPAGAÇÃO: Contexto ausente no estágio assíncrono.")
        return False
    
    logging.info("Processamento assíncrono concluído com sucesso.")
    return True

def process_sync_stage():
    """Simula um estágio síncrono."""
    cid = get_correlation_id()
    if cid is None:
        logging.error("FALHA DE PROPAGAÇÃO: Contexto ausente no estágio síncrono.")
        return False
    
    logging.info("Processamento síncrono concluído com sucesso.")
    return True

async def run_flow(initial_cid: str):
    """Executa o fluxo ponta a ponta, gerenciando o contexto."""
    # 1. Injeção do Contexto no início do fluxo
    token = correlation_id_var.set(initial_cid)
    
    try:
        # 2. Estágio Síncrono
        sync_success = process_sync_stage()
        
        # 3. Estágio Assíncrono (Propagação via ContextVar)
        async_success = await process_async_stage()
        
        return sync_success and async_success
    finally:
        # 4. Limpeza do Contexto
        correlation_id_var.reset(token)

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
