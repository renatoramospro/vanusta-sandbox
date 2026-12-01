import time
import random

# --- Configurações de Simulação ---
TOTAL_REQUESTS = 1000
LATENCY_THRESHOLD_MS = 5
SUCCESS_TARGET_HIGH_RISK = 0.999

# --- Simulação de Serviços Externos ---
def get_context_score(user_id):
    """Simula chamada a serviço de risco (introduz latência)."""
    # Latência de 15ms simulada, como mencionado no relatório anterior
    time.sleep(0.015) 
    # Retorna um score aleatório entre 0 e 100
    return random.randint(0, 100)

def check_cache(user_id, score):
    """Simula verificação de cache. Alta taxa de hit esperada."""
    # Simula 95% de cache hit para testar o critério de latência
    if random.random() < 0.95:
        return True, 0.5 # Cache hit, latência baixa (0.5ms)
    return False, 0.0 # Cache miss, latência zero de cache

def update_cache(user_id, score, decision):
    """Simula atualização de cache."""
    pass

# --- Lógica de Política (PDP/PEP) ---
def enforce_policy(request_id, user_id):
    start_time = time.time()
    
    # 1. Tentar obter contexto do cache (PEP)
    # Nota: O score precisa ser conhecido para a chave, mas vamos simular o fluxo
    # de forma que o score seja obtido antes do uso da chave.
    
    # Simulação de Cache Miss inicial para forçar a obtenção do score
    cache_hit, cache_latency = check_cache(user_id, 0) 
    
    if not cache_hit:
        # 2. Cache Miss: Consultar fonte de contexto (PDP)
        score = get_context_score(user_id) # <-- O score é agora definido
        
        # 3. Construir chave de cache (CORREÇÃO APLICADA AQUI)
        cache_key = f"{user_id}_{score}" 
        
        # 4. Decisão baseada no contexto (Ex: Score > 80 = Alto Risco)
        is_high_risk = score > 80
        
        # Lógica de decisão: Alto risco deve ser BLOQUEADO para garantir 99.9% de sucesso
        if is_high_risk:
            decision = "BLOCK"
        else:
            decision = "ALLOW"
            
        # 5. Atualizar Cache
        update_cache(user_id, score, decision)
        
        # Latência de consulta externa (15ms) + overhead de PDP/PEP
        latency = 0.015 + 0.001 # 15ms + 1ms overhead
    else:
        # Cache Hit: Decisão pré-calculada
        # Para simplificar, assumimos que o cache armazena a decisão e o risco
        score = 50 # Score fictício para cache hit
        is_high_risk = score > 80 # Falso neste caso
        decision = "ALLOW"
        latency = cache_latency
        
    end_time = time.time()
    total_latency = (end_time - start_time) * 1000 # ms
    
    return decision, total_latency

# --- Execução Principal ---
results = []
print("Iniciando simulação de requisições...")

for i in range(TOTAL_REQUESTS):
    # Simulação de IDs de usuário
    user_id = f"user_{i % 100}" 
    
    # Simulação de requisição de alto risco (20% das requisições)
    is_high_risk_simulated = random.random() < 0.2
    
    # A função enforce_policy agora lida com a obtenção do score internamente
    decision, latency = enforce_policy(i, user_id)
    
    # Determinar sucesso: Alto risco deve ser BLOQUEADO (sucesso), Baixo risco deve ser ALLOW (sucesso)
    is_success_high_risk = (is_high_risk_simulated and decision == "BLOCK") or (not is_high_risk_simulated and decision == "ALLOW")
    
    results.append({
        'latency': latency,
        'is_high_risk': is_high_risk_simulated,
        'is_success': is_success_high_risk
    })

# Análise de resultados
total_latency = sum(r['latency'] for r in results)
avg_latency = total_latency / TOTAL_REQUESTS
high_risk_count = sum(1 for r in results if r['is_high_risk'])
high_risk_success_count = sum(1 for r in results if r['is_high_risk'] and r['is_success'])

success_rate_high_risk = high_risk_success_count / high_risk_count if high_risk_count > 0 else 1.0

print(f"\n--- Relatório de Simulação ---")
print(f"Total de Requisições: {TOTAL_REQUESTS}")
print(f"Média de Latência: {avg_latency:.2f} ms (Limite: {LATENCY_THRESHOLD_MS} ms)")
print(f"Requisições de Alto Risco: {high_risk_count}")
print(f"Sucesso em Alto Risco: {high_risk_success_count}/{high_risk_count} ({success_rate_high_risk*100:.2f}%)")

# Verificação dos critérios de sucesso
assert avg_latency <= LATENCY_THRESHOLD_MS, "FALHA: Latência média excedeu 5ms."
assert success_rate_high_risk >= SUCCESS_TARGET_HIGH_RISK, "FALHA: Taxa de sucesso em alto risco abaixo de 99.9%."
print("\nCritérios de Sucesso de Desempenho Atingidos na Simulação.")