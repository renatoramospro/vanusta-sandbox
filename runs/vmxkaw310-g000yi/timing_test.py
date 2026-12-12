import time
import random

# Simulação de um ambiente RTOS/CPU onde o tempo é medido em microssegundos
# Em um ambiente real, usaríamos contadores de ciclo de clock (e.g., DWT_CYCCNT em ARM)
def measure_time(func, *args):
    start = time.perf_counter_ns()
    func(*args)
    end = time.perf_counter_ns()
    return end - start

# --- Cenário 1: Não Mitigado (Vazamento de Timing) ---
# O tempo de execução depende se a chave corresponde ou não.
def compare_non_constant(key1, key2):
    for i in range(len(key1)):
        if key1[i] != key2[i]:
            return False  # Branch dependente do dado
    return True

# --- Cenário 2: Mitigado (Tempo Constante) ---
# Usa operações bitwise (XOR e AND) para evitar branches condicionais
def compare_constant_time(key1, key2):
    diff = 0
    for i in range(len(key1)):
        # XOR para encontrar diferenças, depois OR para acumular o status
        diff |= (ord(key1[i]) ^ ord(key2[i]))
    # O retorno final é independente de onde a primeira diferença ocorreu
    return diff == 0

# --- Teste ---
KEY_SECRET = "secretkey123"
KEY_MATCH = "secretkey123"
KEY_MISMATCH = "wrongkey123"
ITERATIONS = 1000

print("--- Teste de Timing Side-Channel ---")

# 1. Teste Não Mitigado (Variação esperada)
times_non_constant = []
for _ in range(ITERATIONS):
    # Teste com match e mismatch para forçar variação
    t = measure_time(compare_non_constant, KEY_SECRET, KEY_MATCH if random.random() > 0.5 else KEY_MISMATCH)
    times_non_constant.append(t)

avg_nc = sum(times_non_constant) / ITERATIONS
std_nc = (sum((t - avg_nc) ** 2 for t in times_non_constant) / ITERATIONS) ** 0.5

print(f"\n[Não Mitigado] Média de tempo: {avg_nc:.2f} ns")
print(f"[Não Mitigado] Desvio Padrão (Variância): {std_nc:.2f} ns")

# 2. Teste Mitigado (Variância mínima esperada)
times_constant = []
for _ in range(ITERATIONS):
    t = measure_time(compare_constant_time, KEY_SECRET, KEY_MATCH if random.random() > 0.5 else KEY_MISMATCH)
    times_constant.append(t)

avg_c = sum(times_constant) / ITERATIONS
std_c = (sum((t - avg_c) ** 2 for t in times_constant) / ITERATIONS) ** 0.5

print(f"\n[Mitigado] Média de tempo: {avg_c:.2f} ns")
print(f"[Mitigado] Desvio Padrão (Variância): {std_c:.2f} ns")

# 3. Verificação do Critério (Redução de Variância)
if std_nc > 0 and std_c < std_nc:
    reduction_factor = 1 - (std_c / std_nc)
    print(f"\nRedução da Variância: {reduction_factor * 100:.2f}%")
    if reduction_factor >= 0.9:
        print("SUCESSO: Critério de redução de 90% na variância temporal atingido.")
    else:
        print("FALHA: Critério de redução de 90% na variância temporal não atingido.")
else:
    print("\nERRO DE TESTE: Desvio padrão não calculado corretamente.")