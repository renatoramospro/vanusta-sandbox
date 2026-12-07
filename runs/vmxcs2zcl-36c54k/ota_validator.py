import hashlib
import random

# --- Dados e Funções Existentes (Mantidos) ---
FIRMWARE_V1_HASH = hashlib.sha256(b"firmware_v1_data").hexdigest()
FIRMWARE_V2_HASH = hashlib.sha256(b"firmware_v2_data").hexdigest()
FIRMWARE_V3_HASH = hashlib.sha256(b"firmware_v3_data").hexdigest()
SIGNATURE_V2 = "sig_v2_valid"
SIGNATURE_V3 = "sig_v3_valid"
CURRENT_VERSION = 2

def verify_signature(firmware_hash: str, signature: str, expected_version: int) -> bool:
    expected_hash = None
    if expected_version == 2:
        expected_hash = FIRMWARE_V2_HASH
    elif expected_version == 3:
        expected_hash = FIRMWARE_V3_HASH
    if firmware_hash != expected_hash:
        return False
    if expected_version == 2 and signature == SIGNATURE_V2:
        return True
    if expected_version == 3 and signature == SIGNATURE_V3:
        return True
    return False

def validate_ota(firmware_data: dict, current_version: int) -> tuple[bool, str]:
    new_version = firmware_data['version']
    new_hash = firmware_data['hash']
    signature = firmware_data['signature']

    if new_version <= current_version:
        return False, f"Erro de Rollback: Versão {new_version} não é maior que a atual {current_version}."

    if not verify_signature(new_hash, signature, new_version):
        return False, "Erro de Validação: Assinatura ou Hash inválido."

    return True, f"Sucesso: Firmware V{new_version} validado e pronto para instalação."

# --- Simulação de Arquitetura A/B e Testes em Escala ---

# Simulação de falhas controladas (conforme critério de sucesso)
FAILURE_RATE_NETWORK = 0.05  # 5% falha de rede (pacote não chega/corrompe)
FAILURE_RATE_WRITE = 0.01   # 1% falha de gravação (pós-validação, pré-boot)
TOTAL_TESTS = 10000

def simulate_ota_cycle(current_version: int, target_version: int) -> bool:
    """Simula um ciclo completo, incluindo falhas de rede e gravação."""
    
    # 1. Simulação de Falha de Rede (Recebimento/Integridade inicial)
    if random.random() < FAILURE_RATE_NETWORK:
        # Falha de rede resulta em pacote corrompido/incompleto, falha de validação
        return False 

    # 2. Validação Criptográfica
    if target_version == 3:
        update_data = {'version': 3, 'hash': FIRMWARE_V3_HASH, 'signature': SIGNATURE_V3}
    else:
        # Não deve ocorrer em testes de avanço, mas para robustez
        return False 

    success_validation, _ = validate_ota(update_data, current_version)

    if not success_validation:
        return False # Falha de validação (tampering, downgrade)

    # 3. Simulação de Gravação (Arquitetura A/B)
    if random.random() < FAILURE_RATE_WRITE:
        # Falha de gravação: A/B garante que o firmware antigo (V2) permanece funcional.
        # O ciclo de atualização falha, mas o dispositivo NÃO fica brickado.
        # Para a métrica de "taxa de falha de atualização", isso conta como falha de *instalação*, mas não de *segurança*.
        # Contaremos como falha de atualização se o rollback for necessário.
        return False # Falha de instalação, mas o sistema permanece operacional (Rollback Seguro OK)

    # 4. Sucesso Total
    return True

# --- Execução dos Testes ---
successful_updates = 0
failed_updates = 0

for _ in range(TOTAL_TESTS):
    if simulate_ota_cycle(CURRENT_VERSION, 3):
        successful_updates += 1
    else:
        failed_updates += 1

failure_rate = failed_updates / TOTAL_TESTS

print(f"\n--- Relatório de Simulação ({TOTAL_TESTS} testes) ---")
print(f"Total de Sucessos: {successful_updates}")
print(f"Total de Falhas: {failed_updates}")
print(f"Taxa de Falha Observada: {failure_rate:.4f}")

if failure_rate < 0.005:
    print("CRITÉRIO DE SUCESSO ATENDIDO: Taxa de falha < 0.5%")
else:
    print("CRITÉRIO DE SUCESSO NÃO ATENDIDO: Taxa de falha >= 0.5%")