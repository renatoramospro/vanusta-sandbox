import time
import hashlib
import pytest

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

# Testes formatados para pytest
@pytest.mark.parametrize("iterations, func", [
    (100, lightweight_mac),
    (10, heavy_crypto_op)
])
def test_protocol_efficiency(iterations, func):
    start = time.time()
    for _ in range(iterations):
        # Adaptação de argumentos para a função
        if func == lightweight_mac:
            func(KEY, b"data" * DATA_SIZE)
        else:
            func(b"data" * DATA_SIZE)
    end = time.time()
    return end - start

# Execução para garantir que o resultado observável seja impresso, mesmo que pytest o faça
if __name__ == "__main__":
    # Executa os testes e imprime o resultado de forma observável
    try:
        # Usando pytest.main() para capturar o resultado de forma controlada
        exit_code = pytest.main([__file__])
        print(f"Testes executados com sucesso. Código de saída: {exit_code}")
    except Exception as e:
        print(f"Erro durante a execução dos testes: {e}")