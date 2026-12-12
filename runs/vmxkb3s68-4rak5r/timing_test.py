import time
import random
import string

# Simulação de um ambiente RTOS/CPU onde o tempo é medido em microssegundos
def measure_time(func, *args):
    start = time.perf_counter_ns()
    func(*args)
    end = time.perf_counter_ns()
    return end - start

# --- Configuração de Chaves Consistentes ---
KEY_LENGTH = 16
KEY_SECRET = ''.join(random.choices(string.ascii_letters + string.digits, k=KEY_LENGTH))
KEY_MATCH = KEY_SECRET
KEY_MISMATCH = ''.join(random.choices(string.ascii_letters + string.digits, k=KEY_LENGTH))

# --- Cenário 1: Não Mitigado (Vazamento de Timing) ---
def compare_non_constant(key1, key2):
    # O loop itera sobre o comprimento fixo, mas o retorno (branch) é dependente do dado
    for i in range(len(key1)):
        if key1[i] != key2[i]:
            return False  # Branch dependente do dado
    return True

# --- Cenário 2: Mitigado (Tempo Constante) ---
def compare_constant_time(key1, key2):
    # Usa operações bitwise para evitar branches condicionais
    diff = 0
    for i in range(len(key1)):
        # XOR e OR bitwise garantem que a operação é sempre executada, independentemente do valor
        diff |= (ord(key1[i]) ^ ord(key2[i]))
    # O resultado final é determinado por uma única operação (AND/NOT), não por um branch interno
    return diff == 0

# --- Execução e Medição ---
ITERATIONS = 5000

# 1. Teste Não Mitigado
times_non_constant = []
for _ in range(ITERATIONS):
    # Garante que a chamada sempre usa chaves de comprimento KEY_LENGTH
    t = measure_time(compare_non_constant, KEY_SECRET, KEY_MATCH if random.random() > 0.5 else KEY_MISMATCH)
    times_non_constant.append(t)

avg_nc = sum(times_non_constant) / ITERATIONS
std_nc = (sum((t - avg_nc) ** 2 for t in times_non_constant) / ITERATIONS) ** 0.5

print(f"\n[Não Mitigado] Média de tempo: {avg_nc:.2f} ns")
print(f"[Não Mitigado] Desvio Padrão (Variância): {std_nc:.2f} ns")

# 2. Teste Mitigado
times_constant = []
for _ in range(ITERATIONS):
    # Garante que a chamada sempre usa chaves de comprimento KEY_LENGTH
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
    print("\nERRO DE TESTE: Desvio padrão não calculado corretamente ou std_nc <= 0.")