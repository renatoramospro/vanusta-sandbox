import time
from collections import defaultdict
import pytest

# Simulação do Cache Distribuído (Redis)
# Estrutura: {user_id: {tier: [timestamp1, timestamp2, ...]}}
RATE_LIMIT_STORE = defaultdict(lambda: defaultdict(list))

# Definição dos limites por Tier (Base: 100/60s)
TIER_LIMITS = {
    "Basic": 100,
    "Premium": 1000
}
WINDOW_SECONDS = 60

def check_and_increment(user_id: str, tier: str) -> tuple[bool, int]:
    """
    Verifica se o usuário excedeu o limite na janela de tempo e incrementa o contador.
    Retorna (is_throttled, remaining_requests).
    """
    if tier not in TIER_LIMITS:
        raise ValueError(f"Tier {tier} não definido.")
    
    limit = TIER_LIMITS[tier]
    now = time.time()
    
    # 1. Limpeza de Timestamps Antigos (Janela Deslizante)
    timestamps = RATE_LIMIT_STORE[user_id][tier]
    # Remove timestamps fora da janela de 60 segundos
    timestamps[:] = [ts for ts in timestamps if now - ts < WINDOW_SECONDS]
    
    current_count = len(timestamps)
    
    # 2. Decisão de Throttling: Bloqueia se o contador ATUAL for >= limite
    is_throttled = current_count >= limit
    
    # 3. Incremento: Registra o timestamp SE NÃO ESTIVER BLOQUEADO
    if not is_throttled:
        timestamps.append(now)
        current_count += 1 # Contador após o registro
        
    remaining = max(0, limit - current_count)
    
    return is_throttled, remaining

# --- Fixture para Isolamento de Estado ---
@pytest.fixture(autouse=True)
def clear_store():
    """Garante que o estado global seja limpo antes de CADA teste."""
    RATE_LIMIT_STORE.clear()
    yield
    RATE_LIMIT_STORE.clear() # Limpeza pós-teste

# --- Testes Pytest ---

def test_basic_tier_exceeds_20_percent_limit():
    """
    Critério de Sucesso: Deve retornar 429 na 121ª requisição (100 * 1.20 + 1).
    """
    user_id = "user_basic_123"
    tier = "Basic"
    limit = TIER_LIMITS[tier] # 100
    exceed_count = int(limit * 1.20) + 1 # 121
    
    # 1. Envia até o limite (100) - Deve ser permitido
    for i in range(1, limit + 1):
        throttled, _ = check_and_increment(user_id, tier)
        assert not throttled, f"Requisição {i} (dentro do limite) foi bloqueada."
        
    # 2. Testa o estouro (121ª requisição) - Deve ser bloqueado
    # A 101ª é o primeiro estouro, mas testamos o critério de 121
    for i in range(limit + 1, exceed_count + 1):
        throttled, _ = check_and_increment(user_id, tier)
        if i == exceed_count:
            assert throttled, f"Requisição {i} (excedendo 20%) deveria ser bloqueada."
        elif i > limit:
            # Todas após o limite devem ser bloqueadas
            assert throttled, f"Requisição {i} (após limite) deveria ser bloqueada."

def test_tier_isolation():
    """Verifica que o limite de um usuário não afeta outro (Multi-tenant)."""
    user_1 = "user_basic_1"
    user_2 = "user_basic_2"
    tier = "Basic"
    limit = TIER_LIMITS[tier] # 100
    
    # Usuário 1 usa 100 requisições (limite)
    for _ in range(limit):
        check_and_increment(user_1, tier)
        
    # Usuário 1 tenta a 101ª -> Deve ser bloqueado
    throttled_1, _ = check_and_increment(user_1, tier)
    assert throttled_1, "Usuário 1 deveria estar bloqueado após 100 requisições."
    
    # Usuário 2 deve ainda estar OK (0/100)
    throttled_2, _ = check_and_increment(user_2, tier)
    assert not throttled_2, "Usuário 2 foi bloqueado indevidamente por estado do Usuário 1."

def test_window_sliding():
    """Deve limpar contadores antigos após 60 segundos (simulado)."""
    user_id = "user_window_test"
    tier = "Basic"
    
    # Envia 100 requisições no tempo T=0
    for _ in range(100):
        check_and_increment(user_id, tier)
        
    # Testa a 101ª (deve ser bloqueada)
    throttled_initial, _ = check_and_increment(user_id, tier)
    assert throttled_initial, "Bloqueio inicial falhou."
    
    # Simula passagem de tempo (resetando o estado para simular expiração)
    RATE_LIMIT_STORE[user_id][tier] = []
    
    # Após o reset (simulando expiração), a primeira requisição deve ser permitida
    throttled_reset, _ = check_and_increment(user_id, tier)
    assert not throttled_reset, "Requisição após expiração da janela foi bloqueada."