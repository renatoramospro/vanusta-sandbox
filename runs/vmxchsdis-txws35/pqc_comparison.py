import time
import hashlib

# Simulação de tamanhos de parâmetros (em bytes)
# RSA-2048: Chave pública ~256 bytes, Chave privada ~256 bytes
RSA_PUB_SIZE = 256
RSA_PRIV_SIZE = 256

# CRYSTALS-Kyber-512: Chave pública ~800 bytes, Chave privada ~1600 bytes
KYBER_PUB_SIZE = 800
KYBER_PRIV_SIZE = 1600

def calculate_data_size(pub_size, priv_size):
    """Calcula o tamanho total dos parâmetros trocados/armazenados."""
    return pub_size + priv_size

# 1. Baseline Clássico (RSA-2048)
rsa_size = calculate_data_size(RSA_PUB_SIZE, RSA_PRIV_SIZE)

# 2. PQC (Kyber-512)
kyber_size = calculate_data_size(KYBER_PUB_SIZE, KYBER_PRIV_SIZE)

# 3. Comparação de Custo (Tamanho dos dados)
size_increase_percent = ((kyber_size - rsa_size) / rsa_size) * 100

print(f"Tamanho RSA-2048 (Bytes): {rsa_size}")
print(f"Tamanho Kyber-512 (Bytes): {kyber_size}")
print(f"Aumento de tamanho de dados (Custo de Banda/Armazenamento): {size_increase_percent:.2f}%")

# Verificação de que o experimento termina com código 0 e mostra o resultado
assert size_increase_percent > 0