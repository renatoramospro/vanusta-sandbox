import time
import os
import pytest

# --- Configurações do Cenário ---
DATA_SIZE = 128
KEY_SIZE = 32 # 256 bits

# --- Funções de Simulação ---

def simulate_chacha20_encrypt(data: bytes, key: bytes) -> bytes:
    """Simula a operação de criptografia ChaCha20 em um ambiente otimizado (O(N))."""
    result = bytearray(data)
    for i in range(DATA_SIZE):
        # Operação leve simulada, proporcional ao tamanho do bloco
        result[i] = (result[i] ^ (key[i % len(key)] + i)) & 0xFF
    return bytes(result)

def simulate_slow_operation(data: bytes) -> bytes:
    """Simula uma operação computacional ineficiente (O(N^2))."""
    result = bytearray(data)
    for i in range(DATA_SIZE):
        for j in range(DATA_SIZE):
            # Operação intensiva simulada
            result[i] = (result[i] ^ result[j]) & 0xFF
    return bytes(result)

# --- Testes Pytest ---

def test_chacha20_latency_success():
    """Testa se a latência simulada do ChaCha20 é inferior a 5ms."""
    key = os.urandom(KEY_SIZE)
    plaintext = os.urandom(DATA_SIZE)
    
    start_time = time.perf_counter()
    ciphertext = simulate_chacha20_encrypt(plaintext, key)
    end_time = time.perf_counter()
    
    latency_ms = (end_time - start_time) * 1000
    
    # Critério de sucesso: Latência < 5ms
    assert latency_ms < 5.0, f"Latência {latency_ms:.3f}ms excedeu o limite de 5ms."
    assert len(ciphertext) == DATA_SIZE

def test_complexity_impact_contraexample():
    """Comprova que a complexidade teórica (O(N^2) vs O(N)) afeta a latência real."""
    key = os.urandom(KEY_SIZE)
    plaintext = os.urandom(DATA_SIZE)

    # Medição O(N)
    start_fast = time.perf_counter()
    simulate_chacha20_encrypt(plaintext, key)
    end_fast = time.perf_counter()
    latency_fast_ms = (end_fast - start_fast) * 1000

    # Medição O(N^2)
    start_slow = time.perf_counter()
    simulate_slow_operation(plaintext)
    end_slow = time.perf_counter()
    latency_slow_ms = (end_slow - start_slow) * 1000
    
    # O O(N^2) deve ser significativamente maior que o O(N)
    assert latency_slow_ms > latency_fast_ms * 5, "O(N^2) não foi significativamente mais lento que O(N)."

# --- Execução Direta (Para observabilidade fora do pytest) ---
def run_direct_observation():
    """Imprime resultados observáveis se o script for rodado diretamente."""
    print("--- Execução Direta do Experimento (Observável) ---")
    
    # Teste de Latência
    key = os.urandom(KEY_SIZE)
    plaintext = os.urandom(DATA_SIZE)
    start_time = time.perf_counter()
    simulate_chacha20_encrypt(plaintext, key)
    end_time = time.perf_counter()
    latency_ms = (end_time - start_time) * 1000
    print(f"Latência ChaCha20 simulada: {latency_ms:.3f} ms")
    if latency_ms < 5.0:
        print("Resultado: SUCESSO (Latência < 5ms).")
    else:
        print("Resultado: FALHA (Latência >= 5ms).")

    # Teste de Complexidade
    start_fast = time.perf_counter()
    simulate_chacha20_encrypt(plaintext, key)
    end_fast = time.perf_counter()
    latency_fast_ms = (end_fast - start_fast) * 1000

    start_slow = time.perf_counter()
    simulate_slow_operation(plaintext)
    end_slow = time.perf_counter()
    latency_slow_ms = (end_slow - start_slow) * 1000
    
    print("\n--- Contraexemplo (O(N^2) vs O(N)) ---")
    print(f"Latência O(N) simulada: {latency_fast_ms:.3f} ms")
    print(f"Latência O(N^2) simulada: {latency_slow_ms:.3f} ms")
    if latency_slow_ms > latency_fast_ms * 5:
        print("Conclusão: Complexidade teórica afeta drasticamente a latência real.")
    else:
        print("Conclusão: O contraexemplo não demonstrou a diferença esperada na simulação.")


if __name__ == "__main__":
    # Se executado diretamente, mostra o resultado observável
    run_direct_observation()
    # Se executado via pytest, os testes acima são acionados automaticamente.