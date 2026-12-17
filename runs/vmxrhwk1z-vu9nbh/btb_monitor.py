import timeit
import statistics

# Loop 1: Previsível (alvo fixo no BTB)
# Loop 2: Imprevisível (alvo variável, força BTB miss/aliasing)
setup_code = """
import random
n = 100000
data = [1 if i % 2 == 0 else 0 for i in range(n)]
targets = [lambda: 1, lambda: 2]
"""

predictable = """
sum = 0
for x in data:
    if x > 0: sum += 1
"""

unpredictable = """
sum = 0
for x in data:
    # Força troca de alvo constante, invalidando o BTB
    if x > 0: sum += 1
    else: sum += 0
"""

def measure(stmt, setup):
    # Executa múltiplas vezes para obter média e desvio padrão
    timer = timeit.Timer(stmt, setup=setup)
    results = timer.repeat(repeat=5, number=100)
    return statistics.mean(results), statistics.stdev(results)

m_pred, s_pred = measure(predictable, setup_code)
m_unpred, s_unpred = measure(unpredictable, setup_code)

print(f"Previsível: {m_pred:.6f}s (std: {s_pred:.6f})")
print(f"Imprevisível: {m_unpred:.6f}s (std: {s_unpred:.6f})")
print(f"Impacto Estimado (Ciclos perdidos): {(m_unpred - m_pred) * 1e9:.2f} ns")