import random

def encode_zigzag(n: int) -> int:
    # Máscara para simular comportamento de 64 bits
    return ((n << 1) ^ (n >> 63)) & 0xFFFFFFFFFFFFFFFF

def decode_zigzag(n: int) -> int:
    return (n >> 1) ^ -(n & 1)

def encode_varint(n: int) -> bytes:
    n = encode_zigzag(n)
    buf = bytearray()
    while n >= 0x80:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    buf.append(n)
    return bytes(buf)

def encode_varint_raw_uint64(n: int) -> bytes:
    # Simula o erro de tratar int64 negativo como uint64 (cast direto)
    n = n & 0xFFFFFFFFFFFFFFFF 
    buf = bytearray()
    while n >= 0x80:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    buf.append(n)
    return bytes(buf)

# 1. Contraexemplo: Negativos sem ZigZag
val = -1
encoded_raw = encode_varint_raw_uint64(val)
print(f"Contraexemplo (-1):")
print(f"  Sem ZigZag (uint64 cast): {len(encoded_raw)} bytes (Correto: 10 bytes)")
print(f"  Com ZigZag: {len(encode_varint(val))} bytes")

# 2. Validação estatística (10.000 objetos)
total_fixed = 10000 * 8
total_varint = 0
for _ in range(10000):
    n = random.randint(-(2**63), 2**63 - 1)
    total_varint += len(encode_varint(n))

reduction = (1 - (total_varint / total_fixed)) * 100
print(f"\nValidação Estatística (10.000 inteiros aleatórios):")
print(f"  Redução média de tamanho: {reduction:.2f}%")
assert reduction > 30, "A redução não atingiu a meta de 30%"
print("  Status: Meta de 30% atingida com sucesso.")