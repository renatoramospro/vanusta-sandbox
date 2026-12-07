import time
import hashlib

# Simulação de um MAC leve (HMAC-SHA256, mas focado na complexidade)
def lightweight_mac(key, data):
    # Simula o custo de um MAC eficiente
    return hashlib.sha256(key + data).hexdigest()

# Simulação de um processo pesado (ex: RSA-2048, muito mais caro)
def heavy_crypto_op(data):
    # Simula um custo computacional muito maior
    time.sleep(0.005) # Simula latência alta
    return hashlib.sha256(data).hexdigest()

KEY = b"secure_key"
DATA_SIZE = 1024 # Tamanho de dados simulado

# Teste de eficiência
start_light = time.time()
for _ in range(100):
    lightweight_mac(KEY, b"data" * DATA_SIZE)
end_light = time.time()

start_heavy = time.time()
for _ in range(10): # Reduzimos o loop para que o teste não demore muito
    heavy_crypto_op(b"data" * DATA_SIZE)
end_heavy = time.time()

print(f"Tempo total (100x MAC Leve): {end_light - start_light:.4f}s")
print(f"Tempo total (10x Operação Pesada): {end_heavy - start_heavy:.4f}s")