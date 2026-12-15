import random

# Constantes de domínio
MIN_INT64 = -2**63
MAX_INT64 = 2**63 - 1

def check_bounds(n: int):
    if not (MIN_INT64 <= n <= MAX_INT64):
        raise ValueError(f"Valor {n} fora do domínio int64 permitido.")

def encode_zigzag(n: int) -> int:
    check_bounds(n)
    return ((n << 1) ^ (n >> 63)) & 0xFFFFFFFFFFFFFFFF

def encode_varint(n: int) -> bytes:
    n = encode_zigzag(n)
    buf = bytearray()
    while n >= 0x80:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    buf.append(n)
    return bytes(buf)

# Simulação de distribuição mista (80% valores pequenos, 20% grandes)
def generate_realistic_data(n=10000):
    data = []
    for _ in range(n):
        if random.random() < 0.8:
            data.append(random.randint(-1000, 1000))
        else:
            data.append(random.randint(MIN_INT64, MAX_INT64))
    return data

# Teste de integridade e métrica
data = generate_realistic_data()
total_fixed = len(data) * 8
total_varint = sum(len(encode_varint(x)) for x in data)

reduction = (1 - (total_varint / total_fixed)) * 100

print(f"Validação Estatística (10.000 objetos, distribuição mista):")
print(f"  Redução média de tamanho: {reduction:.2f}%")

# Verificação de borda (Cenário 3 do Testador)
try:
    encode_varint(2**63 + 5)
except ValueError as e:
    print(f"  Proteção contra overflow (2^63+5): OK ({e})")

assert reduction > 30, f"A redução de {reduction:.2f}% não atingiu a meta de 30%"
print("  Status: Meta de 30% atingida com sucesso.")