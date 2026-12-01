import time
import random

# Configurações de teste
TOTAL_REQUESTS = 1000
HIGH_RISK_THRESHOLD = 0.8
LATENCY_THRESHOLD_MS = 5.0
SUCCESS_TARGET_HIGH_RISK = 0.999 # 99.9% de sucesso (ou seja, 100% de bloqueio para alto risco)

# Simulação de Cache (TTL de 100ms)
policy_cache = {}

def get_context_score(request_id):
    """Simula chamada a serviço de risco (latência alta, mas rara)"""
    time.sleep(0.015) # 15ms - Excede o limite se chamado sempre
    return random.uniform(0.1, 0.95)

def get_policy_decision(user_id, score):
    """Simula PDP: decide com base no score"""
    if score >= HIGH_RISK_THRESHOLD:
        return "BLOCK"
    return "ALLOW"

def enforce_policy(request_id, user_id):
    start_time = time.perf_counter()
    
    # 1. Tenta obter decisão do cache
    cache_key = f"{user_id}_{score}"
    if cache_key in policy_cache and policy_cache[cache_key]['expiry'] > time.time():
        decision = policy_cache[cache_key]['decision']
        latency = (time.perf_counter() - start_time) * 1000
        return decision, latency
    
    # 2. Cache Miss: Consulta Context Source (simulando latência)
    score = get_context_score(request_id)
    decision = get_policy_decision(user_id, score)
    
    # 3. Armazena no cache
    policy_cache[f"{user_id}_{score}"] = {
        'decision': decision,
        'expiry': time.time() + 0.1
    }
    
    latency = (time.perf_counter() - start_time) * 1000
    return decision, latency

# Execução da simulação
results = []
for i in range(TOTAL_REQUESTS):
    user_id = f"user_{i % 100}" # 100 usuários
    decision, latency = enforce_policy(i, user_id)
    
    is_high_risk = (get_context_score(i) >= HIGH_RISK_THRESHOLD) # Recalculando para simular o contexto real
    
    # Sucesso para alto risco = Bloqueio
    is_success_high_risk = (is_high_risk and decision == "BLOCK") or (not is_high_risk and decision == "ALLOW")
    
    results.append({
        'latency': latency,
        'is_high_risk': is_high_risk,
        'is_success': is_success_high_risk
    })

# Análise de resultados
total_latency = sum(r['latency'] for r in results)
avg_latency = total_latency / TOTAL_REQUESTS
high_risk_count = sum(1 for r in results if r['is_high_risk'])
high_risk_success_count = sum(1 for r in results if r['is_high_risk'] and r['is_success'])

success_rate_high_risk = high_risk_success_count / high_risk_count if high_risk_count > 0 else 1.0

print(f"--- Relatório de Simulação ---")
print(f"Total de Requisições: {TOTAL_REQUESTS}")
print(f"Média de Latência: {avg_latency:.2f} ms (Limite: {LATENCY_THRESHOLD_MS} ms)")
print(f"Requisições de Alto Risco: {high_risk_count}")
print(f"Sucesso em Alto Risco: {high_risk_success_count}/{high_risk_count} ({success_rate_high_risk*100:.2f}%)")

# Verificação dos critérios de sucesso
assert avg_latency <= LATENCY_THRESHOLD_MS, "FALHA: Latência média excedeu 5ms."
assert success_rate_high_risk >= SUCCESS_TARGET_HIGH_RISK, "FALHA: Taxa de sucesso em alto risco abaixo de 99.9%."
print("Critérios de Sucesso de Desempenho Atingidos na Simulação.")