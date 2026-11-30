# Testando o equívoco: Latência Média vs. Latência 99th
import statistics

data = [80, 110, 50] # Latências 99th dos serviços A, B, C
# CORREÇÃO: Importar statistics
mean_latency = statistics.mean(data)
p99_latency = max(data) # Simplificação para demonstrar o foco no pior caso

print(f"Média de Latência: {mean_latency:.2f}ms")
print(f"Pior Caso (99th Proxy): {p99_latency}ms")

# Se o critério fosse apenas a média, o resultado seria enganoso.
# O critério de sucesso exige o 99th percentile.
if p99_latency > 90:
    print("ALERTA: O pior caso (99th) excede o alvo, mesmo que a média seja aceitável.")
else:
    print("O pior caso atende ao alvo.")