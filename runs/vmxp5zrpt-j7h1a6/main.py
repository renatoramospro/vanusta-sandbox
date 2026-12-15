import struct

def encode_zigzag(n: int) -> int:
    # Mapeia inteiros negativos para positivos: 0 -> 0, -1 -> 1, 1 -> 2, -2 -> 3...
    return (n << 1) ^ (n >> 63)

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

def decode_varint(data: bytes) -> tuple[int, int]:
    n = 0
    shift = 0
    for i, byte in enumerate(data):
        n |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return decode_zigzag(n), i + 1
        shift += 7
    raise ValueError("Varint malformado")

# Teste de Integridade e Eficiência
test_values = [0, -1, 1, 127, -128, 300, -300, 2**63 - 1]
print(f"{'Valor':>10} | {'Bytes (Varint)':>15} | {'Tamanho (Fixed 8B)':>18}")
for v in test_values:
    encoded = encode_varint(v)
    decoded, _ = decode_varint(encoded)
    assert v == decoded, f"Falha no round-trip para {v}"
    print(f"{v:10} | {str(list(encoded)):15} | {8:18}")

# Demonstração do equívoco comum: Negativos sem ZigZag
def encode_varint_raw(n: int) -> bytes:
    # Versão ingênua que falha com negativos (trata como unsigned grande)
    buf = bytearray()
    while n > 0:
        buf.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(buf)

print("\n--- Contraexemplo: Negativos sem ZigZag ---")
val = -1
print(f"Valor: {val}")
print(f"Tamanho com ZigZag: {len(encode_varint(val))} bytes")
# O erro comum é tentar codificar o negativo diretamente, resultando em overflow ou erro
try:
    print(f"Tamanho sem ZigZag (tentativa): {len(encode_varint_raw(val))} bytes")
except Exception as e:
    print("A versão sem ZigZag falha ao processar negativos.")