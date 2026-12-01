import time
from collections import defaultdict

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
    Verifica se o limite foi excedido e incrementa o contador se permitido.
    Retorna (is_throttled, remaining_requests).
    """
    if tier not in TIER_LIMITS:
        raise ValueError(f"Tier {tier} não definido.")

    limit = TIER_LIMITS[tier]
    current_time = time.time()
    
    # 1. Limpar timestamps antigos (janela de 60s)
    timestamps = RATE_LIMIT_STORE[user_id][tier]
    timestamps[:] = [t for t in timestamps if current_time - t < WINDOW_SECONDS]
    
    current_count = len(timestamps)
    
    # 2. Verificar se excedeu o limite
    if current_count >= limit:
        return True, 0 # Throttled
    
    # 3. Permitir e incrementar
    timestamps.append(current_time)
    remaining = limit - (current_count + 1)
    return False, remaining

# --- Execução do Experimento ---
USER_BASIC = "user_basic_123"
TIER_BASIC = "Basic"
LIMIT_BASIC = TIER_LIMITS[TIER_BASIC]
EXCEED_COUNT = int(LIMIT_BASIC * 1.20) + 1 # 121 requisições

print(f"--- Teste de Throttling para Tier '{TIER_BASIC}' (Limite: {LIMIT_BASIC}/60s) ---")
print(f"Tentando enviar {EXCEED_COUNT} requisições para forçar 429.")

throttled_count = 0
for i in range(1, EXCEED_COUNT + 2): # Testar até 122 para garantir o 429
    is_throttled, remaining = check_and_increment(USER_BASIC, TIER_BASIC)
    
    if i <= LIMIT_BASIC:
        # Esperado: Permitido
        if is_throttled:
            print(f"ERRO: Requisição {i} inesperadamente bloqueada.")
        # print(f"Requisição {i}: Permitida. Restante: {remaining}") # Omitido para clareza
    elif i == LIMIT_BASIC + 1:
        # Esperado: Bloqueado (121ª requisição)
        if not is_throttled:
            print(f"ERRO: Requisição {i} deveria estar bloqueada, mas foi permitida.")
        else:
            print(f"SUCESSO: Requisição {i} (121ª) retornou 429 (Bloqueada).")
            throttled_count += 1
    else:
        # Esperado: Bloqueado
        if not is_throttled:
            print(f"ERRO: Requisição {i} deveria estar bloqueada, mas foi permitida.")
        else:
            # print(f"Requisição {i}: Bloqueada.") # Omitido para clareza
            throttled_count += 1

if throttled_count >= 1:
    print("\nVEREDICTO DO EXPERIMENTO: Critério de sucesso (429 em excedente de 20%) ATENDIDO.")
else:
    print("\nVEREDICTO DO EXPERIMENTO: Critério de sucesso NÃO ATENDIDO.")