import random

class ConnectionPool:
    """Simula um pool de conexões com contagem de ativos."""
    def __init__(self, initial_size):
        self.initial_size = initial_size
        self.active_connections = 0
        print(f"Pool inicializado com tamanho: {initial_size}")

    def acquire(self):
        if self.active_connections >= self.initial_size:
            raise RuntimeError("Pool esgotado")
        self.active_connections += 1
        return f"Connection_{self.active_connections}"

    def release(self, conn):
        if self.active_connections > 0:
            self.active_connections -= 1
            return True
        return False

def run_flow(pool: ConnectionPool, should_fail: bool):
    """Simula um fluxo de trabalho que usa e deve liberar a conexão."""
    conn = None
    try:
        conn = pool.acquire()
        print(f"  [Fluxo] Conexão {conn} adquirida. Ativas: {pool.active_connections}")
        if should_fail:
            raise ConnectionErr
        print(f"  [Fluxo] Conexão {conn} usada com sucesso.")
    except ConnectionErr:
        print(f"  [Fluxo] Capturado erro: Simulando falha de rede/processamento")
    finally:
        if conn:
            pool.release(conn)
            print(f"  [Fluxo] Conexão {conn} liberada. Ativas: {pool.active_connections}")

class ConnectionErr(Exception):
    """Exceção simulada para falhas de rede/processamento."""
    pass

def test_robustness():
    INITIAL_POOL_SIZE = 5
    NUM_EXECUTIONS = 1000
    pool = ConnectionPool(INITIAL_POOL_SIZE)
    
    # --- Teste de Vazamento (Contraexemplo) ---
    print("\n--- Teste de Vazamento (Sem finally) ---")
    pool_leak = ConnectionPool(1)
    try:
        conn_leak = pool_leak.acquire()
        # NENHUM finally/try-with-resources
        print(f"  [Vazamento] Conexão {conn_leak} adquirida, mas NÃO liberada.")
    except RuntimeError:
        pass
    print(f"  [Vazamento] Conexões ativas após falha: {pool_leak.active_connections} (Esperado: 1, Vazamento detectado)")
    
    # Resetar pool para teste principal
    pool = ConnectionPool(INITIAL_POOL_SIZE)
    
    # --- Teste de Estresse Controlado (Sucesso e Falha) ---
    print("\n--- Teste de Estresse Controlado (Com finally) ---")
    
    # Simular 50% sucesso, 50% falha
    for i in range(NUM_EXECUTIONS):
        should_fail = random.choice([True, False])
        run_flow(pool, should_fail)

    # Verificação final do critério de sucesso
    final_active = pool.active_connections
    print(f"\n--- Resultado Final ---")
    print(f"Execuções totais: {NUM_EXECUTIONS}")
    print(f"Conexões ativas no final: {final_active}")

    # CORREÇÃO: O sucesso é ter 0 conexões ativas em uso, não o tamanho do pool.
    assert final_active == 0, "FALHA: Vazamento de recursos detectado. O pool não retornou ao estado de uso zero."
    print("SUCESSO: Taxa de vazamento de recursos é zero em 1000 execuções simuladas.")

if __name__ == "__main__":
    test_robustness()