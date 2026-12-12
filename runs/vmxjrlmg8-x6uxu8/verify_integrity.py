import hashlib

# Simulação de um componente de hardware (ex: um microcontrolador)
# O 'golden_firmware' é o estado de integridade conhecido e confiável.
GOLDEN_FIRMWARE_HASH = "a1b2c3d4e5f67890abcdef1234567890"

def calculate_current_hash(firmware_data: bytes) -> str:
    """Simula o cálculo do hash do firmware recebido."""
    return hashlib.sha256(firmware_data).hexdigest()

def verify_component_integrity(received_data: bytes, expected_hash: str) -> bool:
    """Verifica se o hash do componente recebido corresponde ao Golden Reference."""
    current_hash = calculate_current_hash(received_data)
    return current_hash == expected_hash

# --- Cenário de Teste Simulado ---

# 1. Cenário de Sucesso (Integridade mantida)
good_firmware = b"firmware_original_v1.0"
print("--- Teste 1: Integridade OK ---")
if verify_component_integrity(good_firmware, GOLDEN_FIRMWARE_HASH):
    print("Resultado: VERIFICADO. Integridade OK.")
else:
    print("Resultado: FALHA. Hash incorreto.")

# 2. Cenário de Ataque (Backdoor inserido - alteração mínima)
# Simula um invasor alterando um byte no firmware
tampered_firmware = b"firmware_original_v1.0X" 
print("\n--- Teste 2: Integridade Comprometida (Backdoor Simulado) ---")
if verify_component_integrity(tampered_firmware, GOLDEN_FIRMWARE_HASH):
    print("Resultado: FALHA DE DETECÇÃO. Hash corresponde, mas deveria ser diferente.")
else:
    print("Resultado: DETECTADO. Hash incorreto, indicando adulteração.")